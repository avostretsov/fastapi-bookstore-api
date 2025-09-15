"""
Mocha/Jasmine style BDD helpers for Python tests.
"""
import functools

class BDDTest:
    """A class for managing BDD-style test execution."""
    
    def __init__(self, description):
        self.description = description
        self.context = {}
        print(f"\n📋 {description}")
    
    def describe(self, description):
        """Create a test description group."""
        print(f"\n  📑 {description}")
        return self
    
    def it(self, should_statement, test_func):
        """Define a test case with an expectation statement."""
        print(f"    ✓ It {should_statement}")
        test_func(self.context)
        return self
    
    def before(self, setup_func):
        """Run before each test."""
        setup_func(self.context)
        return self
    
    def after(self, teardown_func):
        """Run after each test."""
        teardown_func(self.context)
        return self

def describe(description, initial_context=None):
    """Start a BDD test suite with the given description."""
    test = BDDTest(description)
    if initial_context:
        test.context.update(initial_context)
    return test