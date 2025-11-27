from fastapi import FastAPI, APIRouter, HTTPException
from dotenv import load_dotenv
from starlette.middleware.cors import CORSMiddleware
from motor.motor_asyncio import AsyncIOMotorClient
import os
import logging
from pathlib import Path
from pydantic import BaseModel, Field
from typing import List, Optional
from datetime import datetime
from bson import ObjectId


ROOT_DIR = Path(__file__).parent
load_dotenv(ROOT_DIR / '.env')

# MongoDB connection
mongo_url = os.environ['MONGO_URL']
client = AsyncIOMotorClient(mongo_url)
db = client[os.environ['DB_NAME']]

# Create the main app without a prefix
app = FastAPI()

# Create a router with the /api prefix
api_router = APIRouter(prefix="/api")


# Helper function to convert ObjectId to string
def serialize_doc(doc):
    if doc and '_id' in doc:
        doc['_id'] = str(doc['_id'])
    return doc


# Define Models
class Submeter(BaseModel):
    name: str
    description: Optional[str] = ""
    is_active: bool = True
    created_at: datetime = Field(default_factory=datetime.utcnow)

class SubmeterResponse(BaseModel):
    id: str
    name: str
    description: Optional[str] = ""
    is_active: bool
    created_at: datetime

class Reading(BaseModel):
    submeter_id: str
    submeter_name: str
    old_reading: float
    new_reading: float
    rate: float
    consumption: float
    final_amount: float
    reading_date: datetime = Field(default_factory=datetime.utcnow)
    created_at: datetime = Field(default_factory=datetime.utcnow)

class ReadingCreate(BaseModel):
    submeter_id: str
    old_reading: float
    new_reading: float
    rate: float

class ReadingResponse(BaseModel):
    id: str
    submeter_id: str
    submeter_name: str
    old_reading: float
    new_reading: float
    rate: float
    consumption: float
    final_amount: float
    reading_date: datetime
    created_at: datetime

class StatsResponse(BaseModel):
    total_submeters: int
    total_readings: int
    total_consumption: float
    total_amount: float
    recent_readings: List[ReadingResponse]


# Submeter Routes
@api_router.post("/submeters", response_model=SubmeterResponse)
async def create_submeter(submeter: Submeter):
    submeter_dict = submeter.dict()
    result = await db.submeters.insert_one(submeter_dict)
    submeter_dict['id'] = str(result.inserted_id)
    return SubmeterResponse(**submeter_dict)

@api_router.get("/submeters", response_model=List[SubmeterResponse])
async def get_submeters():
    submeters = await db.submeters.find({"is_active": True}).to_list(1000)
    return [SubmeterResponse(id=str(s['_id']), **{k: v for k, v in s.items() if k != '_id'}) for s in submeters]

@api_router.delete("/submeters/{submeter_id}")
async def delete_submeter(submeter_id: str):
    try:
        result = await db.submeters.update_one(
            {"_id": ObjectId(submeter_id)},
            {"$set": {"is_active": False}}
        )
        if result.modified_count == 0:
            raise HTTPException(status_code=404, detail="Submeter not found")
        return {"message": "Submeter deleted successfully"}
    except Exception as e:
        raise HTTPException(status_code=400, detail=str(e))


# Reading Routes
@api_router.post("/readings", response_model=ReadingResponse)
async def create_reading(reading: ReadingCreate):
    # Get submeter details
    try:
        submeter = await db.submeters.find_one({"_id": ObjectId(reading.submeter_id)})
        if not submeter:
            raise HTTPException(status_code=404, detail="Submeter not found")
        
        # Calculate consumption and final amount
        consumption = reading.new_reading - reading.old_reading
        final_amount = consumption * reading.rate
        
        # Create reading document
        reading_dict = {
            "submeter_id": reading.submeter_id,
            "submeter_name": submeter['name'],
            "old_reading": reading.old_reading,
            "new_reading": reading.new_reading,
            "rate": reading.rate,
            "consumption": consumption,
            "final_amount": final_amount,
            "reading_date": datetime.utcnow(),
            "created_at": datetime.utcnow()
        }
        
        result = await db.readings.insert_one(reading_dict)
        reading_dict['id'] = str(result.inserted_id)
        return ReadingResponse(**reading_dict)
    except Exception as e:
        raise HTTPException(status_code=400, detail=str(e))

@api_router.get("/readings", response_model=List[ReadingResponse])
async def get_readings(
    submeter_ids: Optional[str] = None,
    start_date: Optional[str] = None,
    end_date: Optional[str] = None
):
    query = {}
    
    # Filter by submeter IDs (comma-separated)
    if submeter_ids:
        ids_list = [id.strip() for id in submeter_ids.split(',')]
        query['submeter_id'] = {'$in': ids_list}
    
    # Filter by date range
    if start_date or end_date:
        query['reading_date'] = {}
        if start_date:
            query['reading_date']['$gte'] = datetime.fromisoformat(start_date.replace('Z', '+00:00'))
        if end_date:
            # Add one day to include the end date
            end_dt = datetime.fromisoformat(end_date.replace('Z', '+00:00'))
            from datetime import timedelta
            query['reading_date']['$lte'] = end_dt + timedelta(days=1)
    
    readings = await db.readings.find(query).sort("reading_date", -1).to_list(1000)
    return [ReadingResponse(id=str(r['_id']), **{k: v for k, v in r.items() if k != '_id'}) for r in readings]

@api_router.get("/readings/submeter/{submeter_id}", response_model=List[ReadingResponse])
async def get_readings_by_submeter(submeter_id: str):
    readings = await db.readings.find({"submeter_id": submeter_id}).sort("reading_date", -1).to_list(1000)
    return [ReadingResponse(id=str(r['_id']), **{k: v for k, v in r.items() if k != '_id'}) for r in readings]

@api_router.delete("/readings/{reading_id}")
async def delete_reading(reading_id: str):
    try:
        result = await db.readings.delete_one({"_id": ObjectId(reading_id)})
        if result.deleted_count == 0:
            raise HTTPException(status_code=404, detail="Reading not found")
        return {"message": "Reading deleted successfully"}
    except Exception as e:
        raise HTTPException(status_code=400, detail=str(e))

@api_router.post("/readings/bulk-delete")
async def bulk_delete_readings(reading_ids: List[str]):
    try:
        object_ids = [ObjectId(id) for id in reading_ids]
        result = await db.readings.delete_many({"_id": {"$in": object_ids}})
        return {
            "message": f"Successfully deleted {result.deleted_count} reading(s)",
            "deleted_count": result.deleted_count
        }
    except Exception as e:
        raise HTTPException(status_code=400, detail=str(e))


# Stats Route
@api_router.get("/stats", response_model=StatsResponse)
async def get_stats():
    total_submeters = await db.submeters.count_documents({"is_active": True})
    total_readings = await db.readings.count_documents({})
    
    # Calculate total consumption and amount
    pipeline = [
        {
            "$group": {
                "_id": None,
                "total_consumption": {"$sum": "$consumption"},
                "total_amount": {"$sum": "$final_amount"}
            }
        }
    ]
    
    result = await db.readings.aggregate(pipeline).to_list(1)
    total_consumption = result[0]['total_consumption'] if result else 0.0
    total_amount = result[0]['total_amount'] if result else 0.0
    
    # Get recent readings
    recent_readings = await db.readings.find().sort("reading_date", -1).limit(5).to_list(5)
    recent_readings_list = [ReadingResponse(id=str(r['_id']), **{k: v for k, v in r.items() if k != '_id'}) for r in recent_readings]
    
    return StatsResponse(
        total_submeters=total_submeters,
        total_readings=total_readings,
        total_consumption=total_consumption,
        total_amount=total_amount,
        recent_readings=recent_readings_list
    )


# Include the router in the main app
app.include_router(api_router)

app.add_middleware(
    CORSMiddleware,
    allow_credentials=True,
    allow_origins=["*"],
    allow_methods=["*"],
    allow_headers=["*"],
)

# Configure logging
logging.basicConfig(
    level=logging.INFO,
    format='%(asctime)s - %(name)s - %(levelname)s - %(message)s'
)
logger = logging.getLogger(__name__)

@app.on_event("shutdown")
async def shutdown_db_client():
    client.close()
