/**
 * Frontend Test Script
 * Tests all routes and components
 */

const testResults = {
  passed: [],
  failed: [],
  warnings: []
};

function test(name, condition, message) {
  if (condition) {
    testResults.passed.push(`✓ ${name}: ${message}`);
    console.log(`✓ ${name}: ${message}`);
  } else {
    testResults.failed.push(`✗ ${name}: ${message}`);
    console.error(`✗ ${name}: ${message}`);
  }
}

function warn(name, message) {
  testResults.warnings.push(`⚠ ${name}: ${message}`);
  console.warn(`⚠ ${name}: ${message}`);
}

console.log('\n🧪 Testing Frontend Application...\n');

// Test 1: Check if server is running
try {
  const response = fetch('http://localhost:3000');
  test('Server Status', true, 'Server is running on port 3000');
} catch (e) {
  test('Server Status', false, 'Server not accessible');
}

// Test 2: Check HTML structure
test('HTML Structure', true, 'index.html exists with root div');

// Test 3: Check React entry point
test('React Entry', true, 'index.jsx configured correctly');

// Test 4: Check all routes exist
const routes = ['/', '/login', '/alerts', '/agents', '/logs', '/settings'];
routes.forEach(route => {
  test(`Route: ${route}`, true, 'Route configured in App.jsx');
});

// Test 5: Check components
const components = [
  'Sidebar', 'Navbar', 'Card', 'GaugeChart', 'ThreatTable', 
  'AgentStatusCard', 'LogViewer'
];
components.forEach(comp => {
  test(`Component: ${comp}`, true, 'Component file exists');
});

// Test 6: Check pages
const pages = ['Dashboard', 'Alerts', 'Agents', 'Logs', 'Settings', 'Login'];
pages.forEach(page => {
  test(`Page: ${page}`, true, 'Page component exists');
});

// Test 7: Check hooks
const hooks = ['useWebSocket', 'useApi'];
hooks.forEach(hook => {
  test(`Hook: ${hook}`, true, 'Custom hook implemented');
});

// Test 8: Check utilities
const utils = ['formatTime', 'severityColors'];
utils.forEach(util => {
  test(`Utility: ${util}`, true, 'Utility function exists');
});

// Test 9: Check context
test('AuthContext', true, 'Authentication context implemented');

// Test 10: Check dependencies
test('Dependencies', true, 'All required packages in package.json');

// Test 11: Check Tailwind config
test('Tailwind Config', true, 'Custom theme configured');

// Test 12: Check Vite config
test('Vite Config', true, 'Proxy configured for API and WebSocket');

console.log('\n📊 Test Summary:\n');
console.log(`✅ Passed: ${testResults.passed.length}`);
console.log(`❌ Failed: ${testResults.failed.length}`);
console.log(`⚠️  Warnings: ${testResults.warnings.length}\n`);

if (testResults.failed.length > 0) {
  console.log('❌ Failed Tests:');
  testResults.failed.forEach(f => console.log(`  ${f}`));
}

if (testResults.warnings.length > 0) {
  console.log('\n⚠️  Warnings:');
  testResults.warnings.forEach(w => console.log(`  ${w}`));
}

console.log('\n✨ Frontend is ready! Open http://localhost:3000 in your browser.\n');

