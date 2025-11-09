"""
Sample application demonstrating various imports
"""

# Standard library imports
import os
import sys
import json
from datetime import datetime
from pathlib import Path

# Third-party imports listed in requirements
import requests
import numpy as np
import pandas as pd
from flask import Flask, jsonify

# This import is not in requirements.txt - will be flagged
import click

# Another import not in requirements
import pytest


def main():
    """Main application function"""
    app = Flask(__name__)

    @app.route('/')
    def index():
        data = {
            'timestamp': datetime.now().isoformat(),
            'numpy_version': np.__version__,
            'pandas_version': pd.__version__
        }
        return jsonify(data)

    # Use requests
    response = requests.get('https://api.github.com')
    print(f"GitHub API Status: {response.status_code}")

    # Use numpy
    array = np.array([1, 2, 3, 4, 5])
    print(f"Array mean: {array.mean()}")

    # Use pandas
    df = pd.DataFrame({'A': [1, 2, 3], 'B': [4, 5, 6]})
    print(f"DataFrame shape: {df.shape}")


if __name__ == '__main__':
    main()
