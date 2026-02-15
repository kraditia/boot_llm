import os
from google.genai import types

schema_get_files_info = types.FunctionDeclaration(
    name="get_files_info",
    description="Lists files in a specified directory relative to the working directory, providing file size and directory status",
    parameters=types.Schema(
        type=types.Type.OBJECT,
        properties={
            "working_directory": types.Schema(
                type=types.Type.STRING,
                description="Directory path to list files from, relative to the working directory (default is the working directory itself)",
            ),
            "directory": types.Schema(
                type=types.Type.STRING,
                description="The directory to list files from, relative to the working directory (default is current directory)",
            ),
        },
    ),
)

def get_files_info(working_directory, directory="."):
    abs_path = os.path.abspath(working_directory)
    target_directory = os.path.normpath(os.path.join(abs_path, directory))
    valid_target_dir = os.path.commonpath([abs_path, target_directory]) == abs_path
    if not valid_target_dir:
        return f'Error: Cannot list "{directory}" as it is outside the permitted working directory'

    if not os.path.isdir(target_directory):
        return f'Error: "{directory}" is not a directory'
    
    items = []
    for item in os.listdir(target_directory):
        item_path = os.path.join(target_directory, item)
        try:
            items.append({
                "name": item,
                    "file_size": os.path.getsize(item_path),
                    "is_dir": os.path.isdir(item_path),
                })
        except Exception as e:
            print(f'Error: "{item}": {e}')
    
    return items
