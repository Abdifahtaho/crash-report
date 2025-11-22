import React, { useState, useEffect } from 'react';
import axios from 'axios';
import {
  BarChart3, TrendingUp, Users, AlertTriangle,
  Car, User, Bike, Heart, MapPin, Calendar,
  Download, Filter, RefreshCw
} from 'lucide-react';

const API_BASE_URL = 'http://localhost:8000/api';

const AnalyticsDashboard = () => {
  const [dashboardData, setDashboardData] = useState(null);
  const [loading, setLoading] = useState(true);
  const [dateRange, setDateRange] = useState(30);
  const [error, setError] = useState(null);

  useEffect(() => {
    fetchDashboardData();
  }, [dateRange]);

  const fetchDashboardData = async () => {
    try {
      setLoading(true);
      const response = await axios.get(`${API_BASE_URL}/statistics/dashboard/?days=${dateRange}`);
      setDashboardData(response.data);
      setError(null);
    } catch (err) {
      console.error('Error fetching dashboard data:', err);
      setError('Failed to load dashboard data');
    } finally {
      setLoading(false);
    }
  };

  const exportData = async (format = 'excel') => {
    try {
      console.log(`Exporting data in ${format} format...`);
      const response = await axios.get(`${API_BASE_URL}/reports/download-csv/?format=${format}`, {
        responseType: 'blob'
      });

      const url = window.URL.createObjectURL(new Blob([response.data]));
      const link = document.createElement('a');
      link.href = url;
      link.setAttribute('download', `crash_reports_${new Date().toISOString().split('T')[0]}.${format === 'excel' ? 'xlsx' : 'csv'}`);
      document.body.appendChild(link);
      link.click();
      link.remove();

      console.log(`${format.toUpperCase()} export completed successfully`);
    } catch (err) {
      console.error('Export failed:', err);
      if (err.response) {
        console.error('Response status:', err.response.status);
        console.error('Response data:', err.response.data);
      }
      alert(`Export failed: ${err.message}`);
    }
  };

  if (loading) {
    return (
      <div className="flex justify-center items-center h-64">
        <div className="animate-spin rounded-full h-12 w-12 border-b-2 border-blue-600"></div>
      </div>
    );
  }

  if (error) {
    return (
      <div className="text-center py-12">
        <AlertTriangle className="mx-auto h-12 w-12 text-red-500 mb-4" />
        <h3 className="text-lg font-medium text-gray-900 mb-2">Error Loading Dashboard</h3>
        <p className="text-gray-500">{error}</p>
        <button
          onClick={fetchDashboardData}
          className="mt-4 px-4 py-2 bg-blue-600 text-white rounded-md hover:bg-blue-700"
        >
          Try Again
        </button>
      </div>
    );
  }

  if (!dashboardData) {
    return null;
  }

  const {
    recent_reports = [],
    injury_stats = {},
    status_distribution = [],
    location_hotspots = [],
    total_reports_30_days = 0
  } = dashboardData || {};

  // Map API data to expected format
  const total_reports = total_reports_30_days;
  const total_injuries = injury_stats.total_injuries || 0;
  const fatal_injuries = injury_stats.fatal_injuries || 0;
  const serious_injuries = injury_stats.serious_injuries || 0;
  const minor_injuries = injury_stats.minor_injuries || 0;

  // Convert location_hotspots to locations object
  const locations = location_hotspots.reduce((acc, item) => {
    acc[item.location_city] = item.count;
    return acc;
  }, {});

  // Convert status_distribution to collision_types (simplified)
  const collision_types = status_distribution.reduce((acc, item) => {
    acc[item.status] = item.count;
    return acc;
  }, {});

  // Create daily trend from recent reports (simplified)
  const daily_trend = recent_reports.slice(0, 7).map(report => ({
    date: report.created_at,
    reports: 1
  }));

  // Create date range
  const date_range = {
    start: new Date(Date.now() - 30 * 24 * 60 * 60 * 1000).toISOString().split('T')[0],
    end: new Date().toISOString().split('T')[0]
  };

  return (
    <div className="max-w-7xl mx-auto px-4 sm:px-6 lg:px-8">
      {/* Header */}
      <div className="mb-8">
        <div className="flex justify-between items-center">
          <div>
            <h1 className="text-3xl font-bold text-gray-900">Analytics Dashboard</h1>
            <p className="text-gray-600 mt-2">
              Crash report statistics from {date_range?.start || 'N/A'} to {date_range?.end || 'N/A'}
            </p>
          </div>
          <div className="flex space-x-3">
            <select
              value={dateRange}
              onChange={(e) => setDateRange(parseInt(e.target.value))}
              className="px-3 py-2 border border-gray-300 rounded-md focus:outline-none focus:ring-2 focus:ring-blue-500"
            >
              <option value={7}>Last 7 days</option>
              <option value={30}>Last 30 days</option>
              <option value={90}>Last 90 days</option>
              <option value={365}>Last year</option>
            </select>
            <button
              onClick={fetchDashboardData}
              className="px-4 py-2 bg-gray-100 text-gray-700 rounded-md hover:bg-gray-200 flex items-center space-x-2"
            >
              <RefreshCw className="w-4 h-4" />
              <span>Refresh</span>
            </button>
          </div>
        </div>
      </div>

      {/* Key Metrics */}
      <div className="grid grid-cols-1 md:grid-cols-2 lg:grid-cols-4 gap-6 mb-8">
        <div className="bg-white p-6 rounded-lg shadow-sm border">
          <div className="flex items-center">
            <div className="p-2 bg-blue-100 rounded-lg">
              <BarChart3 className="w-6 h-6 text-blue-600" />
            </div>
            <div className="ml-4">
              <p className="text-sm font-medium text-gray-600">Total Reports</p>
              <p className="text-2xl font-bold text-gray-900">{total_reports}</p>
            </div>
          </div>
        </div>

        <div className="bg-white p-6 rounded-lg shadow-sm border">
          <div className="flex items-center">
            <div className="p-2 bg-red-100 rounded-lg">
              <Users className="w-6 h-6 text-red-600" />
            </div>
            <div className="ml-4">
              <p className="text-sm font-medium text-gray-600">Total Injuries</p>
              <p className="text-2xl font-bold text-gray-900">{total_injuries}</p>
            </div>
          </div>
        </div>

        <div className="bg-white p-6 rounded-lg shadow-sm border">
          <div className="flex items-center">
            <div className="p-2 bg-orange-100 rounded-lg">
              <AlertTriangle className="w-6 h-6 text-orange-600" />
            </div>
            <div className="ml-4">
              <p className="text-sm font-medium text-gray-600">Fatal Injuries</p>
              <p className="text-2xl font-bold text-gray-900">{fatal_injuries}</p>
            </div>
          </div>
        </div>

        <div className="bg-white p-6 rounded-lg shadow-sm border">
          <div className="flex items-center">
            <div className="p-2 bg-yellow-100 rounded-lg">
              <TrendingUp className="w-6 h-6 text-yellow-600" />
            </div>
            <div className="ml-4">
              <p className="text-sm font-medium text-gray-600">Serious Injuries</p>
              <p className="text-2xl font-bold text-gray-900">{serious_injuries}</p>
            </div>
          </div>
        </div>
      </div>

      {/* Charts and Details */}
      <div className="grid grid-cols-1 lg:grid-cols-2 gap-8 mb-8">
        {/* Status Distribution */}
        <div className="bg-white p-6 rounded-lg shadow-sm border">
          <h3 className="text-lg font-semibold text-gray-900 mb-4">Report Status</h3>
          <div className="space-y-3">
            {Object.keys(collision_types || {}).length > 0 ? (
              Object.entries(collision_types).map(([status, count]) => (
                <div key={status} className="flex items-center justify-between">
                  <div className="flex items-center space-x-2">
                    {status === 'SUBMITTED' && <AlertTriangle className="w-4 h-4 text-yellow-500" />}
                    {status === 'APPROVED' && <TrendingUp className="w-4 h-4 text-green-500" />}
                    {status === 'REJECTED' && <AlertTriangle className="w-4 h-4 text-red-500" />}
                    {status === 'DRAFT' && <BarChart3 className="w-4 h-4 text-gray-500" />}
                    <span className="text-sm text-gray-700">
                      {status.replace('_', ' ').toLowerCase().replace(/\b\w/g, l => l.toUpperCase())}
                    </span>
                  </div>
                  <span className="text-sm font-semibold text-gray-900">{count}</span>
                </div>
              ))
            ) : (
              <div className="text-center py-8 text-gray-500">
                <BarChart3 className="mx-auto h-12 w-12 text-gray-300 mb-4" />
                <p>No status data available</p>
              </div>
            )}
          </div>
        </div>

        {/* Injury Breakdown */}
        <div className="bg-white p-6 rounded-lg shadow-sm border">
          <h3 className="text-lg font-semibold text-gray-900 mb-4">Injury Breakdown</h3>
          <div className="space-y-4">
            <div className="flex items-center justify-between">
              <span className="text-sm text-gray-700">Fatal Injuries</span>
              <div className="flex items-center space-x-2">
                <div className="w-24 bg-gray-200 rounded-full h-2">
                  <div
                    className="bg-red-600 h-2 rounded-full"
                    style={{ width: `${total_injuries > 0 ? (fatal_injuries / total_injuries) * 100 : 0}%` }}
                  ></div>
                </div>
                <span className="text-sm font-semibold text-gray-900">{fatal_injuries}</span>
              </div>
            </div>
            <div className="flex items-center justify-between">
              <span className="text-sm text-gray-700">Serious Injuries</span>
              <div className="flex items-center space-x-2">
                <div className="w-24 bg-gray-200 rounded-full h-2">
                  <div
                    className="bg-orange-500 h-2 rounded-full"
                    style={{ width: `${total_injuries > 0 ? (serious_injuries / total_injuries) * 100 : 0}%` }}
                  ></div>
                </div>
                <span className="text-sm font-semibold text-gray-900">{serious_injuries}</span>
              </div>
            </div>
            <div className="flex items-center justify-between">
              <span className="text-sm text-gray-700">Minor Injuries</span>
              <div className="flex items-center space-x-2">
                <div className="w-24 bg-gray-200 rounded-full h-2">
                  <div
                    className="bg-yellow-500 h-2 rounded-full"
                    style={{ width: `${total_injuries > 0 ? (minor_injuries / total_injuries) * 100 : 0}%` }}
                  ></div>
                </div>
                <span className="text-sm font-semibold text-gray-900">{minor_injuries}</span>
              </div>
            </div>
          </div>
        </div>
      </div>

      {/* Daily Trend */}
      <div className="bg-white p-6 rounded-lg shadow-sm border mb-8">
        <h3 className="text-lg font-semibold text-gray-900 mb-4">Recent Reports</h3>
        <div className="overflow-x-auto">
          {daily_trend.length > 0 ? (
            <div className="flex space-x-2 min-w-max">
              {daily_trend.map((day, index) => (
                <div key={index} className="flex flex-col items-center space-y-2">
                  <div className="text-xs text-gray-500">
                    {day?.date ? new Date(day.date).toLocaleDateString('en-US', { month: 'short', day: 'numeric' }) : 'N/A'}
                  </div>
                  <div className="w-8 bg-blue-100 rounded-t-sm" style={{ height: `${Math.max((day?.reports || 0) * 4, 8)}px` }}>
                    {(day?.reports || 0) > 0 && (
                      <div className="w-full bg-blue-600 rounded-t-sm" style={{ height: '100%' }}></div>
                    )}
                  </div>
                  <div className="text-xs text-gray-700">{day?.reports || 0}</div>
                </div>
              ))}
            </div>
          ) : (
            <div className="text-center py-8 text-gray-500">
              <BarChart3 className="mx-auto h-12 w-12 text-gray-300 mb-4" />
              <p>No recent reports to display</p>
            </div>
          )}
        </div>
      </div>

      {/* Location Breakdown */}
      <div className="bg-white p-6 rounded-lg shadow-sm border mb-8">
        <h3 className="text-lg font-semibold text-gray-900 mb-4">Top Locations</h3>
        <div className="grid grid-cols-1 md:grid-cols-2 lg:grid-cols-3 gap-4">
          {Object.keys(locations || {}).length > 0 ? (
            Object.entries(locations)
              .sort(([, a], [, b]) => b - a)
              .slice(0, 6)
              .map(([city, count]) => (
                <div key={city} className="flex items-center justify-between p-3 bg-gray-50 rounded-lg">
                  <div className="flex items-center space-x-2">
                    <MapPin className="w-4 h-4 text-gray-500" />
                    <span className="text-sm text-gray-700">{city}</span>
                  </div>
                  <span className="text-sm font-semibold text-gray-900">{count}</span>
                </div>
              ))
          ) : (
            <div className="col-span-full text-center py-8 text-gray-500">
              <MapPin className="mx-auto h-12 w-12 text-gray-300 mb-4" />
              <p>No location data available</p>
            </div>
          )}
        </div>
      </div>

      {/* Export Section */}
      <div className="bg-white p-6 rounded-lg shadow-sm border">
        <h3 className="text-lg font-semibold text-gray-900 mb-4">Export Data</h3>
        <div className="flex space-x-4">
          <button
            onClick={() => exportData('excel')}
            className="px-4 py-2 bg-green-600 text-white rounded-md hover:bg-green-700 flex items-center space-x-2"
          >
            <Download className="w-4 h-4" />
            <span>Export to Excel</span>
          </button>
          <button
            onClick={() => exportData('csv')}
            className="px-4 py-2 bg-blue-600 text-white rounded-md hover:bg-blue-700 flex items-center space-x-2"
          >
            <Download className="w-4 h-4" />
            <span>Export to CSV</span>
          </button>
        </div>
      </div>
    </div>
  );
};

export default AnalyticsDashboard; 