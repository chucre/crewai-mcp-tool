"""
Quick test to verify the McpToolsFactory structure is correct
"""

import sys
import inspect
import os

def test_factory_import():
    """Test that the factory can be imported"""
    try:
        from src.mcp_client_tool import McpToolsFactory
        print('✓ McpToolsFactory imported successfully')
        return McpToolsFactory
    except Exception as e:
        print(f'❌ Failed to import McpToolsFactory: {e}')
        return None

def test_factory_structure(McpToolsFactory):
    """Test the factory's structure and methods"""
    print('\nTesting factory structure...')
    
    # Check methods exist
    required_methods = ['start', 'stop', 'get_tools', '__enter__', '__exit__']
    for method in required_methods:
        if hasattr(McpToolsFactory, method):
            print(f'✓ Method {method} exists')
        else:
            print(f'❌ Method {method} missing')
            return False
    
    # Check properties
    required_props = ['tools', 'is_connected']
    for prop in required_props:
        if hasattr(McpToolsFactory, prop):
            print(f'✓ Property {prop} exists')
        else:
            print(f'❌ Property {prop} missing')
            return False
    
    return True

def test_factory_initialization(McpToolsFactory):
    """Test factory initialization"""
    print('\nTesting factory initialization...')
    
    # Test with URL parameter
    try:
        factory = McpToolsFactory(url="http://test.com/mcp")
        print(f'✓ Factory initialized with URL: {factory.url}')
        print(f'✓ Default transport: {factory.transport}')
    except Exception as e:
        print(f'❌ Failed to initialize with URL: {e}')
        return False
    
    # Test with environment variable
    os.environ['MCP_SERVER_URL'] = 'http://env-test.com/mcp'
    try:
        factory = McpToolsFactory()
        print(f'✓ Factory initialized from env var: {factory.url}')
    except Exception as e:
        print(f'❌ Failed to initialize from env: {e}')
        return False
    finally:
        del os.environ['MCP_SERVER_URL']
    
    # Test error when no URL provided
    try:
        factory = McpToolsFactory()
        print('❌ Should have raised ValueError when no URL provided')
        return False
    except ValueError as e:
        print(f'✓ Correctly raises ValueError when no URL: {str(e)[:50]}...')
    
    return True

def test_factory_signature(McpToolsFactory):
    """Test the factory's __init__ signature"""
    print('\nTesting factory signature...')
    
    sig = inspect.signature(McpToolsFactory.__init__)
    params = list(sig.parameters.keys())[1:]  # Skip 'self'
    print(f'✓ __init__ parameters: {params}')
    
    expected_params = ['url', 'transport', 'headers']
    for param in expected_params:
        if param in params:
            print(f'✓ Parameter {param} found')
        else:
            print(f'❌ Parameter {param} missing')
            return False
    
    return True

def main():
    print('='*60)
    print('Testing MCP Tools Factory Structure')
    print('='*60)
    
    # Test import
    McpToolsFactory = test_factory_import()
    if not McpToolsFactory:
        sys.exit(1)
    
    # Test structure
    if not test_factory_structure(McpToolsFactory):
        sys.exit(1)
    
    # Test initialization
    if not test_factory_initialization(McpToolsFactory):
        sys.exit(1)
    
    # Test signature
    if not test_factory_signature(McpToolsFactory):
        sys.exit(1)
    
    print('\n' + '='*60)
    print('✅ All tests passed! Factory structure is correct.')
    print('='*60)
    
    print('\nUsage Example:')
    print('  from mcp_client_tool import McpToolsFactory')
    print('  ')
    print('  with McpToolsFactory() as tools:')
    print('      agent = Agent(tools=tools, ...)')

if __name__ == '__main__':
    main()
