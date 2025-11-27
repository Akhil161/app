import React, { useEffect, useState } from 'react';
import {
  View,
  Text,
  StyleSheet,
  ScrollView,
  RefreshControl,
  ActivityIndicator,
  TouchableOpacity,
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

interface Stats {
  total_submeters: number;
  total_readings: number;
  total_consumption: number;
  total_amount: number;
  recent_readings: Reading[];
}

export default function DashboardScreen() {
  const [stats, setStats] = useState<Stats | null>(null);
  const [loading, setLoading] = useState(true);
  const [refreshing, setRefreshing] = useState(false);

  const fetchStats = async () => {
    try {
      const response = await axios.get(`${BACKEND_URL}/api/stats`);
      setStats(response.data);
    } catch (error) {
      console.error('Error fetching stats:', error);
    } finally {
      setLoading(false);
      setRefreshing(false);
    }
  };

  useEffect(() => {
    fetchStats();
  }, []);

  const onRefresh = () => {
    setRefreshing(true);
    fetchStats();
  };

  if (loading) {
    return (
      <View style={styles.loadingContainer}>
        <ActivityIndicator size="large" color="#007AFF" />
      </View>
    );
  }

  return (
    <ScrollView
      style={styles.container}
      refreshControl={
        <RefreshControl refreshing={refreshing} onRefresh={onRefresh} />
      }
    >
      <View style={styles.statsGrid}>
        <View style={[styles.statCard, { backgroundColor: '#007AFF' }]}>
          <Ionicons name="speedometer" size={32} color="#FFFFFF" />
          <Text style={styles.statValue}>{stats?.total_submeters || 0}</Text>
          <Text style={styles.statLabel}>Submeters</Text>
        </View>

        <View style={[styles.statCard, { backgroundColor: '#34C759' }]}>
          <Ionicons name="document-text" size={32} color="#FFFFFF" />
          <Text style={styles.statValue}>{stats?.total_readings || 0}</Text>
          <Text style={styles.statLabel}>Readings</Text>
        </View>

        <View style={[styles.statCard, { backgroundColor: '#FF9500' }]}>
          <Ionicons name="flash" size={32} color="#FFFFFF" />
          <Text style={styles.statValue}>
            {stats?.total_consumption.toFixed(2) || 0}
          </Text>
          <Text style={styles.statLabel}>Total Units</Text>
        </View>

        <View style={[styles.statCard, { backgroundColor: '#FF3B30' }]}>
          <Ionicons name="cash" size={32} color="#FFFFFF" />
          <Text style={styles.statValue}>
            ₹{stats?.total_amount.toFixed(2) || 0}
          </Text>
          <Text style={styles.statLabel}>Total Amount</Text>
        </View>
      </View>

      <View style={styles.section}>
        <Text style={styles.sectionTitle}>Recent Readings</Text>
        {stats?.recent_readings.length === 0 ? (
          <View style={styles.emptyState}>
            <Ionicons name="document-text-outline" size={64} color="#C7C7CC" />
            <Text style={styles.emptyText}>No readings yet</Text>
            <Text style={styles.emptySubtext}>
              Add your first meter reading to get started
            </Text>
          </View>
        ) : (
          stats?.recent_readings.map((reading) => (
            <View key={reading.id} style={styles.readingCard}>
              <View style={styles.readingHeader}>
                <View style={styles.readingTitleRow}>
                  <Ionicons name="speedometer" size={20} color="#007AFF" />
                  <Text style={styles.readingTitle}>{reading.submeter_name}</Text>
                </View>
                <Text style={styles.readingDate}>
                  {format(new Date(reading.reading_date), 'MMM dd, yyyy')}
                </Text>
              </View>
              <View style={styles.readingDetails}>
                <View style={styles.readingDetailItem}>
                  <Text style={styles.readingDetailLabel}>Old Reading</Text>
                  <Text style={styles.readingDetailValue}>
                    {reading.old_reading.toFixed(2)}
                  </Text>
                </View>
                <View style={styles.readingDetailItem}>
                  <Text style={styles.readingDetailLabel}>New Reading</Text>
                  <Text style={styles.readingDetailValue}>
                    {reading.new_reading.toFixed(2)}
                  </Text>
                </View>
                <View style={styles.readingDetailItem}>
                  <Text style={styles.readingDetailLabel}>Consumption</Text>
                  <Text style={[styles.readingDetailValue, { color: '#FF9500' }]}>
                    {reading.consumption.toFixed(2)} units
                  </Text>
                </View>
                <View style={styles.readingDetailItem}>
                  <Text style={styles.readingDetailLabel}>Amount</Text>
                  <Text style={[styles.readingDetailValue, { color: '#34C759', fontWeight: '700' }]}>
                    ₹{reading.final_amount.toFixed(2)}
                  </Text>
                </View>
              </View>
            </View>
          ))
        )}
      </View>
    </ScrollView>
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
  statsGrid: {
    flexDirection: 'row',
    flexWrap: 'wrap',
    padding: 8,
    gap: 8,
  },
  statCard: {
    width: '48%',
    padding: 16,
    borderRadius: 12,
    alignItems: 'center',
    justifyContent: 'center',
    minHeight: 120,
  },
  statValue: {
    fontSize: 28,
    fontWeight: '700',
    color: '#FFFFFF',
    marginTop: 8,
  },
  statLabel: {
    fontSize: 14,
    color: '#FFFFFF',
    marginTop: 4,
    opacity: 0.9,
  },
  section: {
    padding: 16,
  },
  sectionTitle: {
    fontSize: 20,
    fontWeight: '700',
    color: '#000000',
    marginBottom: 16,
  },
  emptyState: {
    alignItems: 'center',
    justifyContent: 'center',
    paddingVertical: 48,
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
    marginBottom: 12,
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
    gap: 8,
  },
  readingDetailItem: {
    flexDirection: 'row',
    justifyContent: 'space-between',
    alignItems: 'center',
  },
  readingDetailLabel: {
    fontSize: 14,
    color: '#8E8E93',
  },
  readingDetailValue: {
    fontSize: 14,
    fontWeight: '600',
    color: '#000000',
  },
});
