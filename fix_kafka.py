#!/usr/bin/env python3
"""
Script to fix kafka-python installation issue
Removes old kafka-1.3.5 and installs kafka-python>=2.0.0
"""
import os
import shutil
import subprocess
import sys

def main():
    print("Fixing kafka-python installation...")
    print(f"Python version: {sys.version}")
    print(f"Python executable: {sys.executable}")
    
    # Path to old kafka installation
    user_site_packages = os.path.expanduser("~/Library/Python/3.9/lib/python/site-packages")
    kafka_path = os.path.join(user_site_packages, "kafka")
    kafka_dist_info = os.path.join(user_site_packages, "kafka-1.3.5.dist-info")
    
    print(f"\nChecking for old kafka installation...")
    
    # Check if old kafka exists
    if os.path.exists(kafka_path) or os.path.exists(kafka_dist_info):
        print(f"Found old kafka installation in: {user_site_packages}")
        
        response = input("Do you want to remove the old kafka-1.3.5? (y/n): ")
        if response.lower() == 'y':
            try:
                if os.path.exists(kafka_path):
                    print(f"Removing {kafka_path}...")
                    shutil.rmtree(kafka_path)
                if os.path.exists(kafka_dist_info):
                    print(f"Removing {kafka_dist_info}...")
                    shutil.rmtree(kafka_dist_info)
                print("Old kafka installation removed.")
            except Exception as e:
                print(f"Error removing old kafka: {e}")
                print("You may need to remove it manually:")
                print(f"  rm -rf {kafka_path}")
                print(f"  rm -rf {kafka_dist_info}")
        else:
            print("Skipping removal. Please remove manually if needed.")
    else:
        print("No old kafka installation found.")
    
    # Install new kafka-python
    print("\nInstalling kafka-python>=2.0.0...")
    try:
        # Try to install using pip
        subprocess.check_call([
            sys.executable, "-m", "pip", "install", "--upgrade", 
            "--user", "kafka-python>=2.0.0"
        ])
        print("Successfully installed kafka-python>=2.0.0")
    except subprocess.CalledProcessError as e:
        print(f"Error installing kafka-python: {e}")
        print("\nPlease install manually:")
        print("  pip3 install --user --upgrade 'kafka-python>=2.0.0'")
        return 1
    
    # Verify installation
    print("\nVerifying installation...")
    try:
        import kafka
        print(f"✓ kafka-python version: {kafka.__version__}")
        from kafka import KafkaProducer
        print("✓ KafkaProducer import successful")
        print("\n✅ Kafka installation fixed!")
        return 0
    except Exception as e:
        print(f"✗ Error verifying installation: {e}")
        print("\nPlease restart your Python/IPython session and try again.")
        return 1

if __name__ == "__main__":
    sys.exit(main())

