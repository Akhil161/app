import React, { useEffect, useState } from 'react';
import {
  View,
  Text,
  StyleSheet,
  FlatList,
  ActivityIndicator,
  RefreshControl,
} from 'react-native';
import { Ionicons } from '@expo/vector-icons';
import axios from 'axios';
import { format } from 'date-fns';

const BACKEND_URL = process.env.EXPO_PUBLIC_BACKEND_URL;

interface Reading {
  id: string;
  submeter_name: string;
  old_reading: number;
  new_reading: number;
  rate: number;
  consumption: number;
  final_amount: number;
  reading_date: string;
}

export default function HistoryScreen() {
  const [readings, setReadings] = useState<Reading[]>([]);
  const [loading, setLoading] = useState(true);
  const [refreshing, setRefreshing] = useState(false);

  const fetchReadings = async () => {
    try {
      const response = await axios.get(`${BACKEND_URL}/api/readings`);
      setReadings(response.data);
    } catch (error) {
      console.error('Error fetching readings:', error);
    } finally {
      setLoading(false);
      setRefreshing(false);
    }
  };

  useEffect(() => {
    fetchReadings();
  }, []);

  const onRefresh = () => {
    setRefreshing(true);
    fetchReadings();
  };

  const renderReading = ({ item }: { item: Reading }) => (
    <View style={styles.readingCard}>
      <View style={styles.readingHeader}>
        <View style={styles.readingTitleRow}>
          <Ionicons name="speedometer" size={20} color="#007AFF" />
          <Text style={styles.readingTitle}>{item.submeter_name}</Text>
        </View>
        <Text style={styles.readingDate}>
          {format(new Date(item.reading_date), 'MMM dd, yyyy')}
        </Text>
      </View>
      <View style={styles.readingDetails}>
        <View style={styles.detailRow}>
          <View style={styles.detailItem}>
            <Text style={styles.detailLabel}>Old Reading</Text>
            <Text style={styles.detailValue}>{item.old_reading.toFixed(2)}</Text>
          </View>
          <View style={styles.detailItem}>
            <Text style={styles.detailLabel}>New Reading</Text>
            <Text style={styles.detailValue}>{item.new_reading.toFixed(2)}</Text>
          </View>
        </View>
        <View style={styles.detailRow}>
          <View style={styles.detailItem}>
            <Text style={styles.detailLabel}>Rate</Text>
            <Text style={styles.detailValue}>₹{item.rate.toFixed(2)}</Text>
          </View>
          <View style={styles.detailItem}>
            <Text style={styles.detailLabel}>Consumption</Text>
            <Text style={[styles.detailValue, { color: '#FF9500' }]}>
              {item.consumption.toFixed(2)} units
            </Text>
          </View>
        </View>
        <View style={styles.amountRow}>
          <Text style={styles.amountLabel}>Final Amount</Text>
          <Text style={styles.amountValue}>₹{item.final_amount.toFixed(2)}</Text>
        </View>
      </View>
    </View>
  );

  if (loading) {
    return (
      <View style={styles.loadingContainer}>
        <ActivityIndicator size="large" color="#007AFF" />
      </View>
    );
  }

  return (
    <View style={styles.container}>
      {readings.length === 0 ? (
        <View style={styles.emptyState}>
          <Ionicons name="document-text-outline" size={64} color="#C7C7CC" />
          <Text style={styles.emptyText}>No readings yet</Text>
          <Text style={styles.emptySubtext}>
            Add your first meter reading to see history
          </Text>
        </View>
      ) : (
        <FlatList
          data={readings}
          renderItem={renderReading}
          keyExtractor={(item) => item.id}
          contentContainerStyle={styles.listContent}
          refreshControl={
            <RefreshControl refreshing={refreshing} onRefresh={onRefresh} />
          }
        />
      )}
    </View>
  );
}

const styles = StyleSheet.create({
  container: {
    flex: 1,
    backgroundColor: '#F2F2F7',
  },
  loadingContainer: {
    flex: 1,
    justifyContent: 'center',
    alignItems: 'center',
    backgroundColor: '#F2F2F7',
  },
  emptyState: {
    flex: 1,
    alignItems: 'center',
    justifyContent: 'center',
    padding: 32,
  },
  emptyText: {
    fontSize: 18,
    fontWeight: '600',
    color: '#8E8E93',
    marginTop: 16,
  },
  emptySubtext: {
    fontSize: 14,
    color: '#C7C7CC',
    marginTop: 8,
    textAlign: 'center',
  },
  listContent: {
    padding: 16,
  },
  readingCard: {
    backgroundColor: '#FFFFFF',
    borderRadius: 12,
    padding: 16,
    marginBottom: 12,
    shadowColor: '#000',
    shadowOffset: { width: 0, height: 2 },
    shadowOpacity: 0.1,
    shadowRadius: 4,
    elevation: 3,
  },
  readingHeader: {
    flexDirection: 'row',
    justifyContent: 'space-between',
    alignItems: 'center',
    marginBottom: 16,
    paddingBottom: 12,
    borderBottomWidth: 1,
    borderBottomColor: '#F2F2F7',
  },
  readingTitleRow: {
    flexDirection: 'row',
    alignItems: 'center',
    gap: 8,
  },
  readingTitle: {
    fontSize: 16,
    fontWeight: '600',
    color: '#000000',
  },
  readingDate: {
    fontSize: 12,
    color: '#8E8E93',
  },
  readingDetails: {
    gap: 12,
  },
  detailRow: {
    flexDirection: 'row',
    justifyContent: 'space-between',
    gap: 12,
  },
  detailItem: {
    flex: 1,
  },
  detailLabel: {
    fontSize: 12,
    color: '#8E8E93',
    marginBottom: 4,
  },
  detailValue: {
    fontSize: 16,
    fontWeight: '600',
    color: '#000000',
  },
  amountRow: {
    flexDirection: 'row',
    justifyContent: 'space-between',
    alignItems: 'center',
    marginTop: 8,
    paddingTop: 12,
    borderTopWidth: 1,
    borderTopColor: '#F2F2F7',
  },
  amountLabel: {
    fontSize: 14,
    fontWeight: '600',
    color: '#000000',
  },
  amountValue: {
    fontSize: 20,
    fontWeight: '700',
    color: '#34C759',
  },
});
