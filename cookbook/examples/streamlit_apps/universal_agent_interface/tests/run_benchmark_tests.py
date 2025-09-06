import unittest
import sys

def run_tests():
    """Discover and run benchmark tests."""
    # Create a Test Suite
    suite = unittest.TestSuite()

    # Create a Test Loader
    loader = unittest.TestLoader()

    # Add tests from specific files
    # This allows us to selectively run only the benchmark tests
    benchmark_tests = [
        'tests.test_humaneval',
        'tests.test_hotpotqa',
        'tests.test_drop',
        'tests.test_toolbench',
        'tests.test_multiagentbench'
    ]
    
    for test in benchmark_tests:
        suite.addTests(loader.loadTestsFromName(test))

    # Create a Test Runner
    runner = unittest.TextTestRunner(verbosity=2)

    # Run the tests
    result = runner.run(suite)

    # Exit with a non-zero status code if tests failed
    if not result.wasSuccessful():
        sys.exit(1)

if __name__ == '__main__':
    run_tests()
