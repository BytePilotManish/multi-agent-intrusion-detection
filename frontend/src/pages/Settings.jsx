import { useState, useEffect } from 'react';
import { useApi, apiMethods } from '../hooks/useApi';
import Card from '../components/Card';
import { Save, RefreshCw } from 'lucide-react';

const Settings = () => {
  const [settings, setSettings] = useState({
    detectionThreshold: 0.7,
    autoRetraining: true,
    actionPolicy: 'aggressive',
    logRetention: 30,
  });
  const [saving, setSaving] = useState(false);
  const [saved, setSaved] = useState(false);

  const { data: settingsData } = useApi('/settings', { autoFetch: true });

  useEffect(() => {
    if (settingsData) {
      setSettings(settingsData);
    }
  }, [settingsData]);

  const handleSave = async () => {
    setSaving(true);
    try {
      await apiMethods.updateSettings(settings);
      setSaved(true);
      setTimeout(() => setSaved(false), 3000);
    } catch (error) {
      console.error('Error saving settings:', error);
    } finally {
      setSaving(false);
    }
  };

  return (
    <div className="p-8 space-y-6">
      {/* Header */}
      <div className="flex items-center justify-between">
        <div>
          <h1 className="text-3xl font-bold text-white mb-2">Settings</h1>
          <p className="text-cyber-gray">Configure IDS system parameters</p>
        </div>
        <button
          onClick={handleSave}
          disabled={saving}
          className="flex items-center gap-2 px-4 py-2 bg-cyber-cyan/20 text-cyber-cyan rounded-lg hover:bg-cyber-cyan/30 transition-all disabled:opacity-50"
        >
          {saving ? (
            <RefreshCw className="w-4 h-4 animate-spin" />
          ) : (
            <Save className="w-4 h-4" />
          )}
          {saved ? 'Saved!' : 'Save Changes'}
        </button>
      </div>

      {/* Detection Settings */}
      <Card>
        <h3 className="text-lg font-bold text-white mb-4">Detection Settings</h3>
        <div className="space-y-4">
          <div>
            <label className="block text-sm font-medium text-white mb-2">
              Detection Threshold: {settings.detectionThreshold}
            </label>
            <input
              type="range"
              min="0"
              max="1"
              step="0.1"
              value={settings.detectionThreshold}
              onChange={(e) =>
                setSettings({ ...settings, detectionThreshold: parseFloat(e.target.value) })
              }
              className="w-full h-2 bg-cyber-dark rounded-lg appearance-none cursor-pointer accent-cyber-cyan"
            />
            <div className="flex justify-between text-xs text-cyber-gray mt-1">
              <span>Low (0.0)</span>
              <span>High (1.0)</span>
            </div>
          </div>
        </div>
      </Card>

      {/* Learning Settings */}
      <Card>
        <h3 className="text-lg font-bold text-white mb-4">Learning Settings</h3>
        <div className="space-y-4">
          <div className="flex items-center justify-between">
            <div>
              <label className="block text-sm font-medium text-white mb-1">
                Auto Retraining
              </label>
              <p className="text-xs text-cyber-gray">
                Automatically retrain models with new threat samples
              </p>
            </div>
            <button
              onClick={() => setSettings({ ...settings, autoRetraining: !settings.autoRetraining })}
              className={`
                relative w-14 h-8 rounded-full transition-all duration-300
                ${settings.autoRetraining ? 'bg-cyber-cyan' : 'bg-cyber-gray'}
              `}
            >
              <span
                className={`
                  absolute top-1 left-1 w-6 h-6 bg-white rounded-full transition-all duration-300
                  ${settings.autoRetraining ? 'translate-x-6' : 'translate-x-0'}
                `}
              />
            </button>
          </div>
        </div>
      </Card>

      {/* Action Policy */}
      <Card>
        <h3 className="text-lg font-bold text-white mb-4">Action Policy</h3>
        <div className="space-y-4">
          <div>
            <label className="block text-sm font-medium text-white mb-2">
              Response Strategy
            </label>
            <select
              value={settings.actionPolicy}
              onChange={(e) => setSettings({ ...settings, actionPolicy: e.target.value })}
              className="w-full px-4 py-2 bg-cyber-dark/50 border border-cyber-gray/30 rounded-lg text-white focus:outline-none focus:border-cyber-cyan/50"
            >
              <option value="conservative">Conservative</option>
              <option value="balanced">Balanced</option>
              <option value="aggressive">Aggressive</option>
            </select>
            <p className="text-xs text-cyber-gray mt-1">
              {settings.actionPolicy === 'conservative' && 'Minimal actions, high confidence required'}
              {settings.actionPolicy === 'balanced' && 'Moderate response to threats'}
              {settings.actionPolicy === 'aggressive' && 'Quick response, proactive blocking'}
            </p>
          </div>
        </div>
      </Card>

      {/* Log Settings */}
      <Card>
        <h3 className="text-lg font-bold text-white mb-4">Log Settings</h3>
        <div className="space-y-4">
          <div>
            <label className="block text-sm font-medium text-white mb-2">
              Log Retention Period: {settings.logRetention} days
            </label>
            <input
              type="range"
              min="7"
              max="90"
              step="1"
              value={settings.logRetention}
              onChange={(e) =>
                setSettings({ ...settings, logRetention: parseInt(e.target.value) })
              }
              className="w-full h-2 bg-cyber-dark rounded-lg appearance-none cursor-pointer accent-cyber-cyan"
            />
            <div className="flex justify-between text-xs text-cyber-gray mt-1">
              <span>7 days</span>
              <span>90 days</span>
            </div>
          </div>
        </div>
      </Card>
    </div>
  );
};

export default Settings;

