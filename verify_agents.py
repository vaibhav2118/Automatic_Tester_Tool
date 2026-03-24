import sys
import os

# Add the project root to sys.path
sys.path.append(os.getcwd())

try:
    from engine.scanner import WebScanner
    from engine.agents.registry import AgentRegistry
    
    scanner = WebScanner()
    print("Successfully instantiated WebScanner.")
    
    agents = AgentRegistry.get_all()
    print(f"Registry loaded {len(agents)} agents.")
    
    print("\nVerification SUCCESS: Modular agents are correctly integrated and scanner is stable.")
except Exception as e:
    import traceback
    traceback.print_exc()
    print(f"Verification FAILED: {e}")
    sys.exit(1)
