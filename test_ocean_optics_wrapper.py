import os
import jpype
import jpype.imports
from pathlib import Path


def test_wrapper_creation():
    """Test if the OmniDriver wrapper can be created without a physical device."""
    
    # Path to OmniDriver.jar
    omnidriver_path = Path(r'C:\Program Files\Ocean Optics\OmniDriver\OOI_HOME\OmniDriver.jar')
    
    # Check if the JAR file exists
    if not omnidriver_path.exists():
        print(f"Warning: OmniDriver.jar not found at {omnidriver_path}")
        alt_path = input("Please enter the correct path to OmniDriver.jar: ")
        omnidriver_path = Path(alt_path)
        if not omnidriver_path.exists():
            raise FileNotFoundError(f"OmniDriver.jar not found at {omnidriver_path}")
    
    try:
        # Start JVM if not already started
        if not jpype.isJVMStarted():
            print("Starting JVM...")
            jpype.startJVM(classpath=[str(omnidriver_path)])
            print("JVM started successfully")
        else:
            print("JVM already started")
        
        # Import the Wrapper class
        print("Importing OmniDriver wrapper class...")
        from com.oceanoptics.omnidriver.api.wrapper import Wrapper
        print("Successfully imported Wrapper class")
        
        # Create wrapper instance
        print("Creating wrapper instance...")
        wrapper = Wrapper()
        print("Successfully created wrapper instance!")
        
        # List available methods
        print("\nAvailable methods in Wrapper class:")
        methods = [method for method in dir(wrapper) if not method.startswith('_')]
        for method in sorted(methods[:20]):  # Show first 20 methods
            print(f"  - {method}")
        if len(methods) > 20:
            print(f"  ... and {len(methods) - 20} more methods")
        
        # Try to get version info using different possible method names
        version_methods = [
            'getVersion', 'getVersionNumber', 'getDriverVersion', 
            'getWrapperVersion', 'getAPIVersion', 'getOmniDriverVersion'
        ]
        
        version = None
        for method_name in version_methods:
            if method_name in methods:
                try:
                    method = getattr(wrapper, method_name)
                    version = method()
                    print(f"\nFound version using {method_name}(): {version}")
                    break
                except:
                    print(f"Method {method_name}() exists but failed to execute")
        
        if version is None:
            print("\nCould not find a working version method, but wrapper was created successfully")
        
        return True, wrapper
        
    except Exception as e:
        print(f"Error creating wrapper: {e}")
        return False, None
    

def shutdown():
    """Shutdown the JVM."""
    if jpype.isJVMStarted():
        jpype.shutdownJVM()
        print("JVM shutdown complete")


if __name__ == "__main__":
    try:
        success, wrapper = test_wrapper_creation()
        
        if success:
            print("\nTest successful! The OmniDriver wrapper can be created.")
            print("This confirms that the Java bridge is working correctly.")
            print("Note: No actual device connection was attempted.")
            
            # Try to get number of spectrometers (safe operation)
            try:
                num_devices = wrapper.openAllSpectrometers()
                print(f"\nNumber of connected spectrometers: {num_devices}")
            except:
                print("\nCould not check for connected spectrometers (this is normal if no device is connected)")
        else:
            print("\nTest failed. Could not create the OmniDriver wrapper.")
            print("Check that the JAR file path is correct and the Java environment is properly set up.")
    
    finally:
        # Always shutdown the JVM when done
        shutdown()
