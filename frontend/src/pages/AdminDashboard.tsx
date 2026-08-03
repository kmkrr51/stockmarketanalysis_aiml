import React, { useState, useEffect } from 'react';
import { useAppSelector } from '../hooks/useRedux';
import apiClient from '../services/api';
import { Card, Button } from '../components/UI';

interface SystemMetrics {
  uptime: number;
  cpu_usage: number;
  memory_usage: number;
  database_connections: number;
  cache_size: number;
  active_predictions: number;
  total_users: number;
}

interface LogEntry {
  timestamp: string;
  level: string;
  message: string;
}

export const AdminDashboard: React.FC = () => {
  const [metrics, setMetrics] = useState<SystemMetrics | null>(null);
  const [logs, setLogs] = useState<LogEntry[]>([]);
  const [loading, setLoading] = useState(true);

  useEffect(() => {
    const fetchMetrics = async () => {
      try {
        const response = await apiClient.get('/admin/metrics');
        setMetrics(response.data);
      } catch (error) {
        console.error('Failed to fetch metrics:', error);
      }
    };

    const fetchLogs = async () => {
      try {
        const response = await apiClient.get('/admin/logs?limit=50');
        setLogs(response.data);
      } catch (error) {
        console.error('Failed to fetch logs:', error);
      }
    };

    Promise.all([fetchMetrics(), fetchLogs()]).finally(() => {
      setLoading(false);
    });

    // Refresh every 30 seconds
    const interval = setInterval(() => {
      fetchMetrics();
      fetchLogs();
    }, 30000);

    return () => clearInterval(interval);
  }, []);

  if (loading) return <div>Loading...</div>;

  return (
    <div className="space-y-6 p-6">
      <h1 className="text-3xl font-bold text-gray-900 dark:text-white">
        Admin Dashboard
      </h1>

      {/* System Metrics */}
      <div className="grid grid-cols-2 md:grid-cols-4 gap-4">
        {metrics && (
          <>
            <Card>
              <div className="text-center">
                <p className="text-sm text-gray-600 dark:text-gray-400">Uptime</p>
                <p className="text-2xl font-bold text-gray-900 dark:text-white">
                  {(metrics.uptime / 3600).toFixed(1)}h
                </p>
              </div>
            </Card>

            <Card>
              <div className="text-center">
                <p className="text-sm text-gray-600 dark:text-gray-400">CPU</p>
                <p className="text-2xl font-bold text-gray-900 dark:text-white">
                  {metrics.cpu_usage.toFixed(1)}%
                </p>
              </div>
            </Card>

            <Card>
              <div className="text-center">
                <p className="text-sm text-gray-600 dark:text-gray-400">Memory</p>
                <p className="text-2xl font-bold text-gray-900 dark:text-white">
                  {metrics.memory_usage.toFixed(1)}%
                </p>
              </div>
            </Card>

            <Card>
              <div className="text-center">
                <p className="text-sm text-gray-600 dark:text-gray-400">DB Connections</p>
                <p className="text-2xl font-bold text-gray-900 dark:text-white">
                  {metrics.database_connections}/10
                </p>
              </div>
            </Card>

            <Card>
              <div className="text-center">
                <p className="text-sm text-gray-600 dark:text-gray-400">Total Users</p>
                <p className="text-2xl font-bold text-gray-900 dark:text-white">
                  {metrics.total_users}
                </p>
              </div>
            </Card>

            <Card>
              <div className="text-center">
                <p className="text-sm text-gray-600 dark:text-gray-400">Active Predictions</p>
                <p className="text-2xl font-bold text-gray-900 dark:text-white">
                  {metrics.active_predictions}
                </p>
              </div>
            </Card>
          </>
        )}
      </div>

      {/* Recent Logs */}
      <Card>
        <div className="flex justify-between items-center mb-4">
          <h2 className="text-xl font-bold text-gray-900 dark:text-white">Recent Logs</h2>
          <Button size="sm" variant="secondary">
            View All Logs
          </Button>
        </div>

        <div className="overflow-x-auto">
          <table className="w-full">
            <thead className="bg-gray-50 dark:bg-gray-800">
              <tr>
                <th className="px-4 py-2 text-left text-sm font-semibold">Timestamp</th>
                <th className="px-4 py-2 text-left text-sm font-semibold">Level</th>
                <th className="px-4 py-2 text-left text-sm font-semibold">Message</th>
              </tr>
            </thead>
            <tbody>
              {logs.map((log, idx) => (
                <tr key={idx} className="border-t border-gray-200 dark:border-gray-700">
                  <td className="px-4 py-2 text-sm text-gray-600 dark:text-gray-400">
                    {log.timestamp}
                  </td>
                  <td className="px-4 py-2 text-sm">
                    <span
                      className={`px-2 py-1 rounded text-xs font-semibold ${
                        log.level === 'ERROR'
                          ? 'bg-red-100 text-red-800 dark:bg-red-900 dark:text-red-200'
                          : log.level === 'WARN'
                          ? 'bg-yellow-100 text-yellow-800 dark:bg-yellow-900 dark:text-yellow-200'
                          : 'bg-green-100 text-green-800 dark:bg-green-900 dark:text-green-200'
                      }`}
                    >
                      {log.level}
                    </span>
                  </td>
                  <td className="px-4 py-2 text-sm text-gray-900 dark:text-white">
                    {log.message}
                  </td>
                </tr>
              ))}
            </tbody>
          </table>
        </div>
      </Card>

      {/* Management Actions */}
      <Card>
        <h2 className="text-xl font-bold text-gray-900 dark:text-white mb-4">
          Management
        </h2>
        <div className="grid grid-cols-1 md:grid-cols-3 gap-4">
          <Button variant="secondary">Clear Cache</Button>
          <Button variant="secondary">Restart Workers</Button>
          <Button variant="secondary">Download Logs</Button>
          <Button variant="secondary">Database Backup</Button>
          <Button variant="secondary">Health Check</Button>
          <Button variant="danger">Maintenance Mode</Button>
        </div>
      </Card>
    </div>
  );
};

export default AdminDashboard;
