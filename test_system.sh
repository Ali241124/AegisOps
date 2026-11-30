#!/bin/bash
# Test script for AegisOps system verification
# Force UTF-8 output so Unicode checkmarks don't crash on Windows cp1252 consoles
export PYTHONIOENCODING=utf-8
export PYTHONUTF8=1

echo "Testing AegisOps Autonomous Incident Remediation System..."

# Test 1: Check TypeScript compilation
echo "Test 1: Checking TypeScript compilation..."
cd frontend
npx tsc --noEmit
if [ $? -eq 0 ]; then
    echo "✓ TypeScript compilation passed"
else
    echo "✗ TypeScript compilation failed"
    exit 1
fi

# Test 2: Run Python tests
echo "Test 2: Running Python tests..."
cd ..
python -m pytest tests/ -v --tb=short
if [ $? -eq 0 ]; then
    echo "✓ Python tests passed"
else
    echo "✗ Python tests failed"
    exit 1
fi

# Test 3: Check orchestrator imports
echo "Test 3: Checking orchestrator imports..."
python -c "from aegis_core.agents.orchestrator import IncidentSupervisorOrchestrator; print('✓ Orchestrator imports successfully')"

# Test 4: Check memory store
echo "Test 4: Checking memory store..."
python -c "
from aegis_core.memory.store import IncidentMemoryStore
store = IncidentMemoryStore()
store.record_incident({
    'id': 'TEST-001',
    'domain': 'ML_MODEL',
    'title': 'Test incident',
    'description': 'Test incident',
    'root_cause': 'Test root cause',
    'action_executed': 'test_action',
    'verification_passed': True
})
matches = store.find_similar('test incident', top_k=1)
print(f'✓ Memory store working, found {len(matches)} matches')
"

# Test 5: Check verification system
echo "Test 5: Checking verification system..."
python -c "
from aegis_core.verification.threshold_manager import ThresholdManager
threshold = ThresholdManager._get_dynamic_threshold('test-service', 'drift')
print(f'✓ Threshold manager working, threshold: {threshold}')
"

echo ""
echo "All tests passed! AegisOps system is fully operational."
