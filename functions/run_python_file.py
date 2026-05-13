import os, subprocess
from google import genai
from google.genai import types


schema_run_python_file = types.FunctionDeclaration(
    name="run_python_file",
    description="Runs the Python function and returns the resulting outputs",
    parameters=types.Schema(
        type=types.Type.OBJECT,
        properties={
            "file_path": types.Schema(
                type=types.Type.STRING,
                description="File to be executed by the Python call",
            ),
            "args": types.Schema(
                type=types.Type.ARRAY,
                description="The arguments used to run a specific Python program and provide its arguments", 
                items=types.Schema(
                    type=types.Type.STRING,
                )         
            ),
        },
        required=["file_path"],
    ),
)


def run_python_file(working_directory, file_path, args=None):

    try:
        working_dir_abs = os.path.abspath(working_directory)
        abs_file_path = os.path.normpath(os.path.join(working_dir_abs, file_path))
        valid_target_dir = os.path.commonpath([working_dir_abs, abs_file_path]) == working_dir_abs
        if not valid_target_dir:
            return f'Error: Cannot execute "{file_path}" as it is outside the permitted working directory'
        
        if not os.path.isfile(abs_file_path):
            return f'Error: "{file_path}" does not exist or is not a regular file'
        
        if not abs_file_path.endswith(".py"):
            return f'Error: "{file_path}" is not a Python file'
        
        command = ["python", abs_file_path]
        if args is not None:
            command.extend(args)
               
        process = subprocess.run(command, capture_output=True, cwd=working_dir_abs, timeout=30, text=True)

        output = []
        if process.returncode != 0:
            output.append(f"Process exited with code {process.returncode}")
        if process.stderr == "" and process.stdout == "":
            output.append("No output produced")
        if process.stdout != "":
            output.append(f"STDOUT: {process.stdout}")
        if process.stderr != "":       
            output.append(f"STDERR: {process.stderr}")
        
        return "\n".join(output)
        
    except Exception as e:
        return f"Error: executing Python file: {e}"