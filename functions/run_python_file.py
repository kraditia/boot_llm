import os 
import subprocess
from google.genai import types

schema_run_python_file = types.FunctionDeclaration(
    name="run_python_file",
    description="Runs a Python file in a specified directory relative to the working directory",
    parameters=types.Schema(
        type=types.Type.OBJECT,
        properties={
            "working_directory": types.Schema(
                type=types.Type.STRING,
                description="The working directory relative to which the Python file will be executed",
            ),
            "file_path": types.Schema(
                type=types.Type.STRING,
                description="The path to the Python file to run, relative to the working directory",
            ),
            "args": types.Schema(
                type=types.Type.ARRAY,
                description="Arguments to pass to the Python file",
                items=types.Schema(type=types.Type.STRING),
            ),
        },
    ),
)

def run_python_file(working_directory, file_path, args=None):
    abs_path = os.path.abspath(working_directory)
    target_directory = os.path.normpath(os.path.join(abs_path, file_path))
    valid_target_dir = os.path.commonpath([abs_path, target_directory]) == abs_path
    if not valid_target_dir:
        return f'Error: Cannot execute "{file_path}" as it is outside the permitted working directory'

    if not os.path.isfile(target_directory):
        return f'Error: "{file_path}" does not exist or is not a regular file'
    
    if not target_directory.endswith('.py'):
       return f'Error: "{file_path}" is not a Python file'
    
    command = ["python", target_directory]
    if args:
        command.extend(args)
    try:
        result = subprocess.run(command, 
                                capture_output=True, 
                                text=True, 
                                cwd=abs_path, 
                                timeout=30)
        
        output_str = ""
        if result.returncode != 0:
            output_str += f'Process exited with code {result.returncode}'
        if not result.stdout.strip() and not result.stderr.strip():
            output_str += 'No output produced.'
        if result.stdout.strip():
            output_str += f"\nSTDOUT:\n{result.stdout.strip()}"
        if result.stderr.strip():
            output_str += f"\nSTDERR:\n{result.stderr.strip()}"
        
        return output_str
    
    except Exception as e:
        return f'Error: executing Python file: {e}'
    
    