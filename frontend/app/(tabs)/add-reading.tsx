import React, { useState, useEffect } from 'react';
import {
  View,
  Text,
  StyleSheet,
  ScrollView,
  TextInput,
  TouchableOpacity,
  ActivityIndicator,
  Alert,
  KeyboardAvoidingView,
  Platform,
} from 'react-native';
import { Ionicons } from '@expo/vector-icons';
import axios from 'axios';
import { useRouter } from 'expo-router';

const BACKEND_URL = process.env.EXPO_PUBLIC_BACKEND_URL;

interface Submeter {
  id: string;
  name: string;
  description: string;
}

export default function AddReadingScreen() {
  const router = useRouter();
  const [submeters, setSubmeters] = useState<Submeter[]>([]);
  const [loading, setLoading] = useState(true);
  const [submitting, setSubmitting] = useState(false);
  const [selectedSubmeter, setSelectedSubmeter] = useState<string>('');
  const [oldReading, setOldReading] = useState('');
  const [newReading, setNewReading] = useState('');
  const [rate, setRate] = useState('');
  const [calculatedConsumption, setCalculatedConsumption] = useState<number | null>(null);
  const [calculatedAmount, setCalculatedAmount] = useState<number | null>(null);

  useEffect(() => {
    fetchSubmeters();
  }, []);

  useEffect(() => {
    calculateValues();
  }, [oldReading, newReading, rate]);

  const fetchSubmeters = async () => {
    try {
      const response = await axios.get(`${BACKEND_URL}/api/submeters`);
      setSubmeters(response.data);
      if (response.data.length > 0) {
        setSelectedSubmeter(response.data[0].id);
      }
    } catch (error) {
      console.error('Error fetching submeters:', error);
      Alert.alert('Error', 'Failed to load submeters');
    } finally {
      setLoading(false);
    }
  };

  const calculateValues = () => {
    const old = parseFloat(oldReading);
    const newVal = parseFloat(newReading);
    const rateVal = parseFloat(rate);

    if (!isNaN(old) && !isNaN(newVal) && !isNaN(rateVal)) {
      const consumption = newVal - old;
      const amount = consumption * rateVal;
      setCalculatedConsumption(consumption);
      setCalculatedAmount(amount);
    } else {
      setCalculatedConsumption(null);
      setCalculatedAmount(null);
    }
  };

  const handleSubmit = async () => {
    if (!selectedSubmeter) {
      Alert.alert('Error', 'Please select a submeter');
      return;
    }

    const old = parseFloat(oldReading);
    const newVal = parseFloat(newReading);
    const rateVal = parseFloat(rate);

    if (isNaN(old) || isNaN(newVal) || isNaN(rateVal)) {
      Alert.alert('Error', 'Please enter valid numbers');
      return;
    }

    if (newVal < old) {
      Alert.alert('Error', 'New reading must be greater than old reading');
      return;
    }

    setSubmitting(true);
    try {
      await axios.post(`${BACKEND_URL}/api/readings`, {
        submeter_id: selectedSubmeter,
        old_reading: old,
        new_reading: newVal,
        rate: rateVal,
      });

      Alert.alert('Success', 'Reading added successfully!', [
        {
          text: 'OK',
          onPress: () => {
            setOldReading('');
            setNewReading('');
            setRate('');
            setCalculatedConsumption(null);
            setCalculatedAmount(null);
            router.push('/(tabs)');
          },
        },
      ]);
    } catch (error) {
      console.error('Error adding reading:', error);
      Alert.alert('Error', 'Failed to add reading');
    } finally {
      setSubmitting(false);
    }
  };

  if (loading) {
    return (
      <View style={styles.loadingContainer}>
        <ActivityIndicator size="large" color="#007AFF" />
      </View>
    );
  }

  if (submeters.length === 0) {
    return (
      <View style={styles.emptyContainer}>
        <Ionicons name="speedometer-outline" size={64} color="#C7C7CC" />
        <Text style={styles.emptyText}>No submeters available</Text>
        <Text style={styles.emptySubtext}>
          Please add a submeter first from the Submeters tab
        </Text>
      </View>
    );
  }

  return (
    <KeyboardAvoidingView
      behavior={Platform.OS === 'ios' ? 'padding' : 'height'}
      style={styles.container}
    >
      <ScrollView style={styles.scrollView}>
        <View style={styles.form}>
          <View style={styles.inputGroup}>
            <Text style={styles.label}>Select Submeter</Text>
            <View style={styles.submeterSelector}>
              {submeters.map((submeter) => (
                <TouchableOpacity
                  key={submeter.id}
                  style={[
                    styles.submeterOption,
                    selectedSubmeter === submeter.id && styles.submeterOptionSelected,
                  ]}
                  onPress={() => setSelectedSubmeter(submeter.id)}
                >
                  <Ionicons
                    name={selectedSubmeter === submeter.id ? 'radio-button-on' : 'radio-button-off'}
                    size={24}
                    color={selectedSubmeter === submeter.id ? '#007AFF' : '#C7C7CC'}
                  />
                  <Text
                    style={[
                      styles.submeterOptionText,
                      selectedSubmeter === submeter.id && styles.submeterOptionTextSelected,
                    ]}
                  >
                    {submeter.name}
                  </Text>
                </TouchableOpacity>
              ))}
            </View>
          </View>

          <View style={styles.inputGroup}>
            <Text style={styles.label}>Old Reading</Text>
            <TextInput
              style={styles.input}
              value={oldReading}
              onChangeText={setOldReading}
              placeholder="Enter old reading"
              keyboardType="decimal-pad"
              placeholderTextColor="#C7C7CC"
            />
          </View>

          <View style={styles.inputGroup}>
            <Text style={styles.label}>New Reading</Text>
            <TextInput
              style={styles.input}
              value={newReading}
              onChangeText={setNewReading}
              placeholder="Enter new reading"
              keyboardType="decimal-pad"
              placeholderTextColor="#C7C7CC"
            />
          </View>

          <View style={styles.inputGroup}>
            <Text style={styles.label}>Rate per Unit (₹)</Text>
            <TextInput
              style={styles.input}
              value={rate}
              onChangeText={setRate}
              placeholder="Enter rate per unit"
              keyboardType="decimal-pad"
              placeholderTextColor="#C7C7CC"
            />
          </View>

          {calculatedConsumption !== null && calculatedAmount !== null && (
            <View style={styles.calculationCard}>
              <Text style={styles.calculationTitle}>Calculation Summary</Text>
              <View style={styles.calculationRow}>
                <Text style={styles.calculationLabel}>Consumption:</Text>
                <Text style={styles.calculationValue}>
                  {calculatedConsumption.toFixed(2)} units
                </Text>
              </View>
              <View style={styles.calculationRow}>
                <Text style={styles.calculationLabel}>Final Amount:</Text>
                <Text style={[styles.calculationValue, styles.finalAmount]}>
                  ₹{calculatedAmount.toFixed(2)}
                </Text>
              </View>
            </View>
          )}

          <TouchableOpacity
            style={[styles.submitButton, submitting && styles.submitButtonDisabled]}
            onPress={handleSubmit}
            disabled={submitting}
          >
            {submitting ? (
              <ActivityIndicator color="#FFFFFF" />
            ) : (
              <>
                <Ionicons name="checkmark-circle" size={24} color="#FFFFFF" />
                <Text style={styles.submitButtonText}>Add Reading</Text>
              </>
            )}
          </TouchableOpacity>
        </View>
      </ScrollView>
    </KeyboardAvoidingView>
  );
}

const styles = StyleSheet.create({
  container: {
    flex: 1,
    backgroundColor: '#F2F2F7',
  },
  scrollView: {
    flex: 1,
  },
  loadingContainer: {
    flex: 1,
    justifyContent: 'center',
    alignItems: 'center',
    backgroundColor: '#F2F2F7',
  },
  emptyContainer: {
    flex: 1,
    justifyContent: 'center',
    alignItems: 'center',
    padding: 32,
    backgroundColor: '#F2F2F7',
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
  form: {
    padding: 16,
  },
  inputGroup: {
    marginBottom: 24,
  },
  label: {
    fontSize: 16,
    fontWeight: '600',
    color: '#000000',
    marginBottom: 8,
  },
  input: {
    backgroundColor: '#FFFFFF',
    borderRadius: 12,
    padding: 16,
    fontSize: 16,
    color: '#000000',
    borderWidth: 1,
    borderColor: '#E5E5EA',
  },
  submeterSelector: {
    gap: 12,
  },
  submeterOption: {
    flexDirection: 'row',
    alignItems: 'center',
    backgroundColor: '#FFFFFF',
    padding: 16,
    borderRadius: 12,
    borderWidth: 1,
    borderColor: '#E5E5EA',
    gap: 12,
  },
  submeterOptionSelected: {
    borderColor: '#007AFF',
    backgroundColor: '#F0F8FF',
  },
  submeterOptionText: {
    fontSize: 16,
    color: '#000000',
  },
  submeterOptionTextSelected: {
    color: '#007AFF',
    fontWeight: '600',
  },
  calculationCard: {
    backgroundColor: '#E8F4FD',
    borderRadius: 12,
    padding: 16,
    marginBottom: 24,
    borderWidth: 1,
    borderColor: '#007AFF',
  },
  calculationTitle: {
    fontSize: 16,
    fontWeight: '700',
    color: '#007AFF',
    marginBottom: 12,
  },
  calculationRow: {
    flexDirection: 'row',
    justifyContent: 'space-between',
    alignItems: 'center',
    marginBottom: 8,
  },
  calculationLabel: {
    fontSize: 14,
    color: '#000000',
  },
  calculationValue: {
    fontSize: 16,
    fontWeight: '600',
    color: '#000000',
  },
  finalAmount: {
    fontSize: 20,
    color: '#34C759',
    fontWeight: '700',
  },
  submitButton: {
    backgroundColor: '#007AFF',
    borderRadius: 12,
    padding: 16,
    flexDirection: 'row',
    alignItems: 'center',
    justifyContent: 'center',
    gap: 8,
  },
  submitButtonDisabled: {
    opacity: 0.6,
  },
  submitButtonText: {
    color: '#FFFFFF',
    fontSize: 18,
    fontWeight: '600',
  },
});
