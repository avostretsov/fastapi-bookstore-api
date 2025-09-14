"""
App package initialization.
"""
import warnings

# Suppress deprecation warnings at the application level
warnings.filterwarnings("ignore", category=DeprecationWarning, 
                      message="'crypt' is deprecated")