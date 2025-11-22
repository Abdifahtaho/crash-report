import React, { useState } from 'react';
import { useForm } from 'react-hook-form';
import axios from 'axios';
import toast from 'react-hot-toast';
import {
  Sun, Cloud, CloudRain, Wind, CloudFog, Zap,
  Car, User, Bike, Truck, Heart,
  Wrench, AlertTriangle, Lightbulb, Droplets,
  Upload, Save, Calendar, MapPin
} from 'lucide-react';

const API_BASE_URL = 'http://localhost:8000/api';

const CrashReportForm = () => {
  const [isSubmitting, setIsSubmitting] = useState(false);
  const [diagramFile, setDiagramFile] = useState(null);

  const { register, handleSubmit, formState: { errors }, reset, watch } = useForm();

  const environmentalConditions = [
    { value: 'CLEAR', label: 'CLEAR', icon: Sun },
    { value: 'RAIN', label: 'RAIN', icon: CloudRain },
    { value: 'WIND', label: 'WIND', icon: Wind },
    { value: 'FOG', label: 'FOG', icon: CloudFog },
    { value: 'LIGHTNING', label: 'LIGHTNING', icon: Zap },
    { value: 'DAY', label: 'DAY', icon: Sun },
    { value: 'DARK', label: 'DARK', icon: Cloud },
    { value: 'OTHER', label: 'OTHER', icon: AlertTriangle }
  ];

  const collisionTypes = [
    { value: 'VEHICLE_COLLISION', label: 'VEHICLE COLLISION', icon: Car },
    { value: 'VEHICLE_PEDESTRIAN', label: 'VEHICLE & PEDESTRIAN', icon: User },
    { value: 'VEHICLE_BICYCLE', label: 'VEHICLE & BICYCLE', icon: Bike },
    { value: 'VEHICLE_ANIMAL', label: 'VEHICLE & ANIMAL', icon: Heart },
    { value: 'OTHER', label: 'OTHER', icon: Truck }
  ];

  const roadwayConditions = [
    { value: 'DAMAGED_ROADWAY', label: 'DAMAGED ROADWAY', icon: Wrench },
    { value: 'NO_ROAD_SIGNS', label: 'NO ROAD SIGNS', icon: AlertTriangle },
    { value: 'NO_STREET_LIGHTS', label: 'NO STREET LIGHTS', icon: Lightbulb },
    { value: 'WATER_ON_ROAD', label: 'WATER ON ROAD', icon: Droplets },
    { value: 'POOR_MAINTENANCE', label: 'POOR MAINTENANCE', icon: Wrench }
  ];

  const onSubmit = async (data) => {
    setIsSubmitting(true);
    try {
      const formData = new FormData();

      // Get arrays from form data and ensure they are arrays
      const selectedEnvironmentalConditions = Array.isArray(data.environmental_conditions)
        ? data.environmental_conditions
        : data.environmental_conditions
          ? [data.environmental_conditions]
          : [];
      formData.append('environmental_conditions', JSON.stringify(selectedEnvironmentalConditions));
      console.log('DEBUG: Environmental conditions:', selectedEnvironmentalConditions);

      const selectedCollisionTypes = Array.isArray(data.collision_type)
        ? data.collision_type
        : data.collision_type
          ? [data.collision_type]
          : [];
      formData.append('collision_type', JSON.stringify(selectedCollisionTypes));
      console.log('DEBUG: Collision types:', selectedCollisionTypes);

      // Get roadway conditions from the form data and ensure it's an array
      const selectedRoadwayConditions = Array.isArray(data.roadway_conditions)
        ? data.roadway_conditions
        : data.roadway_conditions
          ? [data.roadway_conditions]
          : [];
      formData.append('roadway_conditions', JSON.stringify(selectedRoadwayConditions));
      formData.append('roadway_conditions', JSON.stringify(selectedRoadwayConditions));
      console.log('DEBUG: Roadway conditions:', selectedRoadwayConditions);

      // Handle deceased persons
      if (data.deceased_persons) {
        formData.append('deceased_persons', JSON.stringify(data.deceased_persons));
      }

      // Add all other form fields (strings, numbers)
      Object.keys(data).forEach(key => {
        if (!key.startsWith('environmental_conditions_') &&
          !key.startsWith('collision_type_') &&
          !key.startsWith('roadway_conditions_')) {
          formData.append(key, data[key]);
        }
      });

      // Add diagram file if selected
      if (diagramFile) {
        formData.append('diagram', diagramFile);
      }

      await axios.post(`${API_BASE_URL}/reports/`, formData, {
        headers: {
          'Content-Type': 'multipart/form-data',
        },
      });

      toast.success('Crash report submitted successfully!');
      reset();
      setDiagramFile(null);
    } catch (error) {
      console.error('Error submitting report:', error);
      if (error.response && error.response.data) {
        toast.error(`Failed to submit crash report: ${JSON.stringify(error.response.data)}`);
      } else {
        toast.error('Failed to submit crash report. Please try again.');
      }
    } finally {
      setIsSubmitting(false);
    }
  };

  const handleDiagramChange = (e) => {
    const file = e.target.files[0];
    if (file) {
      setDiagramFile(file);
    }
  };

  return (
    <div className="max-w-6xl mx-auto">
      <div className="bg-white shadow-lg rounded-lg overflow-hidden">
        {/* Header */}
        <div className="bg-blue-600 text-white px-6 py-4">
          <h1 className="text-2xl font-bold text-center">CRASH REPORT FORM</h1>
        </div>

        <form onSubmit={handleSubmit(onSubmit)} className="p-6">
          <div className="grid grid-cols-1 lg:grid-cols-2 gap-8">

            {/* Left Column */}
            <div className="space-y-6">

              {/* General Information */}
              <div className="bg-gray-50 p-4 rounded-lg">
                <h2 className="text-lg font-semibold mb-4 text-gray-800">GENERAL INFORMATION</h2>

                <div className="grid grid-cols-1 md:grid-cols-2 gap-4">
                  <div>
                    <label className="block text-sm font-medium text-gray-700 mb-1">
                      <Calendar className="inline w-4 h-4 mr-1" />
                      DATE
                    </label>
                    <input
                      type="date"
                      {...register('date', { required: 'Date is required' })}
                      className="w-full px-3 py-2 border border-gray-300 rounded-md focus:outline-none focus:ring-2 focus:ring-blue-500"
                    />
                    {errors.date && <p className="text-red-500 text-sm mt-1">{errors.date.message}</p>}
                  </div>

                  <div className="md:col-span-2">
                    <label className="block text-sm font-medium text-gray-700 mb-1">
                      <MapPin className="inline w-4 h-4 mr-1" />
                      LOCATION (CITY/TOWN, ROAD, LANDMARK)
                    </label>
                    <input
                      type="text"
                      placeholder="City/Town"
                      {...register('location_city', { required: 'City is required' })}
                      className="w-full px-3 py-2 border border-gray-300 rounded-md focus:outline-none focus:ring-2 focus:ring-blue-500 mb-2"
                    />
                    <input
                      type="text"
                      placeholder="Road"
                      {...register('location_road', { required: 'Road is required' })}
                      className="w-full px-3 py-2 border border-gray-300 rounded-md focus:outline-none focus:ring-2 focus:ring-blue-500 mb-2"
                    />
                    <input
                      type="text"
                      placeholder="Landmark (optional)"
                      {...register('location_landmark')}
                      className="w-full px-3 py-2 border border-gray-300 rounded-md focus:outline-none focus:ring-2 focus:ring-blue-500"
                    />
                  </div>
                </div>
              </div>

              {/* Environmental Conditions */}
              <div className="bg-gray-50 p-4 rounded-lg">
                <h2 className="text-lg font-semibold mb-4 text-gray-800">ENVIRONMENTAL/WEATHER CONDITIONS</h2>
                <div className="grid grid-cols-2 md:grid-cols-4 gap-3">
                  {environmentalConditions.map((condition) => {
                    const Icon = condition.icon;
                    return (
                      <label key={condition.value} className="flex items-center space-x-2 cursor-pointer">
                        <input
                          type="checkbox"
                          value={condition.value}
                          {...register('environmental_conditions')}
                          className="rounded border-gray-300 text-blue-600 focus:ring-blue-500"
                        />
                        <Icon className="w-5 h-5 text-gray-600" />
                        <span className="text-sm text-gray-700">{condition.label}</span>
                      </label>
                    );
                  })}
                </div>
              </div>

              {/* Type of Collision */}
              <div className="bg-gray-50 p-4 rounded-lg">
                <h2 className="text-lg font-semibold mb-4 text-gray-800">TYPE OF COLLISION</h2>
                <div className="grid grid-cols-1 md:grid-cols-2 gap-3">
                  {collisionTypes.map((type) => {
                    const Icon = type.icon;
                    return (
                      <label key={type.value} className="flex items-center space-x-2 cursor-pointer">
                        <input
                          type="checkbox"
                          value={type.value}
                          {...register('collision_type')}
                          className="rounded border-gray-300 text-blue-600 focus:ring-blue-500"
                        />
                        <Icon className="w-5 h-5 text-gray-600" />
                        <span className="text-sm text-gray-700">{type.label}</span>
                      </label>
                    );
                  })}
                </div>
              </div>

              {/* Vehicles Involved - Vehicle A */}
              <div className="bg-gray-50 p-4 rounded-lg">
                <h2 className="text-lg font-semibold mb-4 text-gray-800">VEHICLES INVOLVED - VEHICLE A</h2>
                <div className="grid grid-cols-1 md:grid-cols-2 gap-4">
                  <div>
                    <label className="block text-sm font-medium text-gray-700 mb-1">VEHICLE TYPE</label>
                    <input
                      type="text"
                      {...register('vehicle_a_type', { required: 'Vehicle type is required' })}
                      className="w-full px-3 py-2 border border-gray-300 rounded-md focus:outline-none focus:ring-2 focus:ring-blue-500"
                    />
                  </div>

                  <div>
                    <label className="block text-sm font-medium text-gray-700 mb-1">LICENSE PLATE NO.</label>
                    <input
                      type="text"
                      {...register('vehicle_a_license_plate', { required: 'License plate is required' })}
                      className="w-full px-3 py-2 border border-gray-300 rounded-md focus:outline-none focus:ring-2 focus:ring-blue-500"
                    />
                  </div>

                  <div>
                    <label className="block text-sm font-medium text-gray-700 mb-1">DRIVER'S NAME</label>
                    <input
                      type="text"
                      {...register('vehicle_a_driver_name', { required: 'Driver name is required' })}
                      className="w-full px-3 py-2 border border-gray-300 rounded-md focus:outline-none focus:ring-2 focus:ring-blue-500"
                    />
                  </div>

                  <div>
                    <label className="block text-sm font-medium text-gray-700 mb-1">GENDER</label>
                    <div className="flex space-x-4">
                      <label className="flex items-center">
                        <input
                          type="radio"
                          value="MALE"
                          {...register('vehicle_a_driver_gender', { required: 'Gender is required' })}
                          className="mr-2"
                        />
                        MALE
                      </label>
                      <label className="flex items-center">
                        <input
                          type="radio"
                          value="FEMALE"
                          {...register('vehicle_a_driver_gender')}
                          className="mr-2"
                        />
                        FEMALE
                      </label>
                    </div>
                  </div>

                  <div>
                    <label className="block text-sm font-medium text-gray-700 mb-1">SEAT BELT</label>
                    <div className="flex space-x-4">
                      <label className="flex items-center">
                        <input
                          type="radio"
                          value="YES"
                          {...register('vehicle_a_seat_belt', { required: 'Seat belt status is required' })}
                          className="mr-2"
                        />
                        YES
                      </label>
                      <label className="flex items-center">
                        <input
                          type="radio"
                          value="NO"
                          {...register('vehicle_a_seat_belt')}
                          className="mr-2"
                        />
                        NO
                      </label>
                    </div>
                  </div>
                </div>
              </div>

              {/* Injured Persons */}
              <div className="bg-gray-50 p-4 rounded-lg">
                <h2 className="text-lg font-semibold mb-4 text-gray-800">INJURED PERSONS</h2>
                <div className="grid grid-cols-2 md:grid-cols-4 gap-4">
                  <div>
                    <label className="block text-sm font-medium text-gray-700 mb-1">FATAL</label>
                    <input
                      type="number"
                      min="0"
                      {...register('fatal_injuries', { min: 0 })}
                      className="w-full px-3 py-2 border border-gray-300 rounded-md focus:outline-none focus:ring-2 focus:ring-blue-500"
                    />
                  </div>

                  <div>
                    <label className="block text-sm font-medium text-gray-700 mb-1">SERIOUS</label>
                    <input
                      type="number"
                      min="0"
                      {...register('serious_injuries', { min: 0 })}
                      className="w-full px-3 py-2 border border-gray-300 rounded-md focus:outline-none focus:ring-2 focus:ring-blue-500"
                    />
                  </div>

                  <div>
                    <label className="block text-sm font-medium text-gray-700 mb-1">MINOR</label>
                    <input
                      type="number"
                      min="0"
                      {...register('minor_injuries', { min: 0 })}
                      className="w-full px-3 py-2 border border-gray-300 rounded-md focus:outline-none focus:ring-2 focus:ring-blue-500"
                    />
                  </div>

                  <div>
                    <label className="block text-sm font-medium text-gray-700 mb-1">TOTAL OCCUPANTS</label>
                    <input
                      type="number"
                      min="0"
                      {...register('total_occupants', { min: 0 })}
                      className="w-full px-3 py-2 border border-gray-300 rounded-md focus:outline-none focus:ring-2 focus:ring-blue-500"
                    />
                  </div>
                </div>
              </div>

              {/* Deceased Persons Details */}
              {watch('fatal_injuries') > 0 && (
                <div className="bg-red-50 p-4 rounded-lg border border-red-200">
                  <h2 className="text-lg font-semibold mb-4 text-red-800">DECEASED PERSON DETAILS</h2>
                  {[...Array(parseInt(watch('fatal_injuries') || 0))].map((_, index) => (
                    <div key={index} className="mb-4 p-4 bg-white rounded border border-red-100">
                      <h3 className="text-sm font-medium text-red-700 mb-2">Deceased Person #{index + 1}</h3>
                      <div className="grid grid-cols-1 md:grid-cols-2 gap-4">
                        <div>
                          <label className="block text-xs font-medium text-gray-700 mb-1">NAME</label>
                          <input
                            type="text"
                            {...register(`deceased_persons.${index}.name`)}
                            className="w-full px-2 py-1 border border-gray-300 rounded focus:outline-none focus:ring-1 focus:ring-red-500"
                          />
                        </div>
                        <div>
                          <label className="block text-xs font-medium text-gray-700 mb-1">AGE</label>
                          <input
                            type="number"
                            {...register(`deceased_persons.${index}.age`)}
                            className="w-full px-2 py-1 border border-gray-300 rounded focus:outline-none focus:ring-1 focus:ring-red-500"
                          />
                        </div>
                        <div>
                          <label className="block text-xs font-medium text-gray-700 mb-1">GENDER</label>
                          <select
                            {...register(`deceased_persons.${index}.gender`)}
                            className="w-full px-2 py-1 border border-gray-300 rounded focus:outline-none focus:ring-1 focus:ring-red-500"
                          >
                            <option value="">Select...</option>
                            <option value="MALE">Male</option>
                            <option value="FEMALE">Female</option>
                          </select>
                        </div>
                        <div>
                          <label className="block text-xs font-medium text-gray-700 mb-1">ROLE</label>
                          <select
                            {...register(`deceased_persons.${index}.role`)}
                            className="w-full px-2 py-1 border border-gray-300 rounded focus:outline-none focus:ring-1 focus:ring-red-500"
                          >
                            <option value="">Select...</option>
                            <option value="DRIVER">Driver</option>
                            <option value="PASSENGER">Passenger</option>
                            <option value="PEDESTRIAN">Pedestrian</option>
                            <option value="CYCLIST">Cyclist</option>
                          </select>
                        </div>
                      </div>
                    </div>
                  ))}
                </div>
              )}

              {/* Reporting Officer */}
              <div className="bg-gray-50 p-4 rounded-lg">
                <h2 className="text-lg font-semibold mb-4 text-gray-800">REPORTING OFFICER</h2>
                <div className="grid grid-cols-1 md:grid-cols-2 gap-4">
                  <div>
                    <label className="block text-sm font-medium text-gray-700 mb-1">NAME</label>
                    <input
                      type="text"
                      {...register('officer_name', { required: 'Officer name is required' })}
                      className="w-full px-3 py-2 border border-gray-300 rounded-md focus:outline-none focus:ring-2 focus:ring-blue-500"
                    />
                  </div>

                  <div>
                    <label className="block text-sm font-medium text-gray-700 mb-1">BADGE NO.</label>
                    <input
                      type="text"
                      {...register('officer_badge_number', { required: 'Badge number is required' })}
                      className="w-full px-3 py-2 border border-gray-300 rounded-md focus:outline-none focus:ring-2 focus:ring-blue-500"
                    />
                  </div>
                </div>
              </div>
            </div>

            {/* Right Column */}
            <div className="space-y-6">

              {/* Diagram */}
              <div className="bg-gray-50 p-4 rounded-lg">
                <h2 className="text-lg font-semibold mb-4 text-gray-800">DIAGRAM</h2>
                <div className="border-2 border-dashed border-gray-300 rounded-lg p-6 text-center">
                  <Upload className="mx-auto h-12 w-12 text-gray-400 mb-4" />
                  <input
                    type="file"
                    accept="image/*"
                    onChange={handleDiagramChange}
                    className="hidden"
                    id="diagram-upload"
                  />
                  <label htmlFor="diagram-upload" className="cursor-pointer">
                    <span className="text-blue-600 hover:text-blue-500">Upload diagram</span>
                    <span className="text-gray-500"> or drag and drop</span>
                  </label>
                  {diagramFile && (
                    <p className="text-sm text-gray-600 mt-2">Selected: {diagramFile.name}</p>
                  )}
                </div>
              </div>

              {/* Vehicle B */}
              <div className="bg-gray-50 p-4 rounded-lg">
                <h2 className="text-lg font-semibold mb-4 text-gray-800">VEHICLE B</h2>
                <div className="grid grid-cols-1 md:grid-cols-2 gap-4">
                  <div>
                    <label className="block text-sm font-medium text-gray-700 mb-1">VEHICLE TYPE</label>
                    <input
                      type="text"
                      {...register('vehicle_b_type', { required: 'Vehicle type is required' })}
                      className="w-full px-3 py-2 border border-gray-300 rounded-md focus:outline-none focus:ring-2 focus:ring-blue-500"
                    />
                  </div>

                  <div>
                    <label className="block text-sm font-medium text-gray-700 mb-1">LICENSE PLATE NO.</label>
                    <input
                      type="text"
                      {...register('vehicle_b_license_plate', { required: 'License plate is required' })}
                      className="w-full px-3 py-2 border border-gray-300 rounded-md focus:outline-none focus:ring-2 focus:ring-blue-500"
                    />
                  </div>

                  <div>
                    <label className="block text-sm font-medium text-gray-700 mb-1">DRIVER'S NAME</label>
                    <input
                      type="text"
                      {...register('vehicle_b_driver_name', { required: 'Driver name is required' })}
                      className="w-full px-3 py-2 border border-gray-300 rounded-md focus:outline-none focus:ring-2 focus:ring-blue-500"
                    />
                  </div>

                  <div>
                    <label className="block text-sm font-medium text-gray-700 mb-1">AGE</label>
                    <input
                      type="number"
                      min="16"
                      max="120"
                      {...register('vehicle_b_driver_age', { required: 'Age is required', min: 16, max: 120 })}
                      className="w-full px-3 py-2 border border-gray-300 rounded-md focus:outline-none focus:ring-2 focus:ring-blue-500"
                    />
                  </div>

                  <div>
                    <label className="block text-sm font-medium text-gray-700 mb-1">DRIVER'S LICENSE</label>
                    <div className="flex space-x-4">
                      <label className="flex items-center">
                        <input
                          type="radio"
                          value="YES"
                          {...register('vehicle_b_driver_license', { required: 'License status is required' })}
                          className="mr-2"
                        />
                        YES
                      </label>
                      <label className="flex items-center">
                        <input
                          type="radio"
                          value="NO"
                          {...register('vehicle_b_driver_license')}
                          className="mr-2"
                        />
                        NO
                      </label>
                    </div>
                  </div>

                  <div>
                    <label className="block text-sm font-medium text-gray-700 mb-1">CONDITION</label>
                    <div className="flex space-x-4">
                      <label className="flex items-center">
                        <input
                          type="radio"
                          value="NORMAL"
                          {...register('vehicle_b_driver_condition', { required: 'Condition is required' })}
                          className="mr-2"
                        />
                        NORMAL
                      </label>
                      <label className="flex items-center">
                        <input
                          type="radio"
                          value="ALCOHOL"
                          {...register('vehicle_b_driver_condition')}
                          className="mr-2"
                        />
                        ALCOHOL
                      </label>
                      <label className="flex items-center">
                        <input
                          type="radio"
                          value="DRUGS"
                          {...register('vehicle_b_driver_condition')}
                          className="mr-2"
                        />
                        DRUGS
                      </label>
                    </div>
                  </div>
                </div>
              </div>

              {/* Roadway Conditions */}
              <div className="bg-gray-50 p-4 rounded-lg">
                <h2 className="text-lg font-semibold mb-4 text-gray-800">ROADWAY CONDITION</h2>
                <div className="grid grid-cols-1 md:grid-cols-2 gap-3">
                  {roadwayConditions.map((condition) => {
                    const Icon = condition.icon;
                    return (
                      <label key={condition.value} className="flex items-center space-x-2 cursor-pointer">
                        <input
                          type="checkbox"
                          value={condition.value}
                          {...register('roadway_conditions')}
                          className="rounded border-gray-300 text-blue-600 focus:ring-blue-500"
                        />
                        <Icon className="w-5 h-5 text-gray-600" />
                        <span className="text-sm text-gray-700">{condition.label}</span>
                      </label>
                    );
                  })}
                </div>
              </div>
            </div>
          </div>

          {/* Submit Button */}
          <div className="mt-8 flex justify-center">
            <button
              type="submit"
              disabled={isSubmitting}
              className="bg-blue-600 hover:bg-blue-700 disabled:bg-gray-400 text-white font-bold py-3 px-8 rounded-lg flex items-center space-x-2 transition-colors"
            >
              <Save className="w-5 h-5" />
              <span>{isSubmitting ? 'Submitting...' : 'Submit Crash Report'}</span>
            </button>
          </div>
        </form>
      </div>
    </div>
  );
};

export default CrashReportForm; 