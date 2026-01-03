import os
import subprocess
from google.genai import types

schema_run_python_file = types.FunctionDeclaration(
    name="run_python_file",
    description="Run Python files",
    parameters=types.Schema(
        type=types.Type.OBJECT,
        properties={
            "file_path": types.Schema(
                type=types.Type.STRING,
                description="Path to the file that's going to be run.",
            ),
            "args": types.Schema(
                type=types.Type.ARRAY,
                description="Array of additional arguments.",
                items=types.Schema(
                    type=types.Type.STRING,
                    description="A single string argument to pass to the Python file."
                )
            ),
        },
        required=["file_path"]
    ),
)


def run_python_file(working_directory, file_path, args=None):
    try:
        working_dir_abs = os.path.abspath(working_directory)
        target_file = os.path.normpath(os.path.join(working_dir_abs, file_path))
        valid_target_file = os.path.commonpath([working_dir_abs, target_file]) == working_dir_abs

        if not valid_target_file:
            return f'Error: Cannot execute "{file_path}" as it is outside the permitted working directory'

        if not os.path.isfile(target_file):
            return f'Error: "{file_path}" does not exist or is not a regular file'

        if not target_file.endswith(".py"):
            return f'Error: "{file_path}" is not a Python file'

        command = ["python", target_file]
        
        if args:
            command.extend(args)

        process = subprocess.run(command, cwd=working_dir_abs, text=True, timeout=30, capture_output=True)

        output = []
        if process.returncode:
            output.append("Process exited with code X")
        
        if not process.stdout and not process.stderr:
            output.append("No output produced")
        else:
            output.append(f"STDOUT: {process.stdout}, STDERR: {process.stderr}")

        return "\n".join(output)

    except Exception as e:
        return f"Error: executing Python file: {e}"

def main():
    run_python_file("calculator", "pkg/morelorem.txt")

if __name__ == "__main__":
    main()