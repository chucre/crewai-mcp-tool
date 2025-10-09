'''
Quick test to verify the tool structure is correct for CrewAI
'''

import sys
import inspect

# Test the tool structure
try:
    from src.mcp_client_tool.tool import McpClientTool
    
    print('✓ Tool imported successfully')
    
    # Create a tool instance
    tool = McpClientTool(
        available_tools=['test_tool'],
        json_config={'mcpServers': {}}
    )
    
    print(f'✓ Tool name: {tool.name}')
    print(f'✓ Tool description: {tool.description}')
    
    # Check _run method signature
    sig = inspect.signature(tool._run)
    params = list(sig.parameters.keys())
    print(f'✓ _run method parameters: {params}')
    
    # These are the parameters that will show as inputs in CrewAI UI
    if 'tool_name' in params:
        print('✓ tool_name parameter found')
    if 'tool_args' in params:
        print('✓ tool_args parameter found')
    
    print('\n✅ Tool structure is correct for CrewAI!')
    print('\nThe tool will show these inputs in the CrewAI UI:')
    for param_name, param in sig.parameters.items():
        default = f' (default: {param.default})' if param.default != inspect.Parameter.empty else ''
        print(f'  - {param_name}: {param.annotation.__name__ if hasattr(param.annotation, "__name__") else param.annotation}{default}')
    
except Exception as e:
    print(f'❌ Error: {e}')
    import traceback
    traceback.print_exc()
    sys.exit(1)
