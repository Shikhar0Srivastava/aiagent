from google.genai import types
from functions.get_files_info import schema_get_files_info, get_files_info
from functions.get_file_content import schema_get_file_content, get_file_content
from functions.write_file import schema_write_file, write_file
from functions.run_python_file import schema_run_python_file, run_python_file
from config import WORKING_DIR

available_functions = types.Tool(
    function_declarations=[schema_get_files_info, schema_get_file_content, schema_write_file, schema_run_python_file],
)

working_dir_dict = {
    'get_files_info': get_files_info,
    'get_file_content': get_file_content,
    'write_file': write_file,
    'run_python_file': run_python_file
}

def call_function(function_call_part, verbose=False):
    function_name = function_call_part.name
    function_arguments = dict(function_call_part.args)

    if verbose:
        print(f"Calling function: {function_name}({function_arguments})")
    else:
        print(f" - Calling function: {function_name}")
    
    if not function_name in working_dir_dict:
        return types.Content(
            role="tool",
            parts=[
                types.Part.from_function_response(
                    name=function_name,
                    response={"error": f"Unknown function: {function_name}"},
                )
            ],
        )
    
    function_arguments['working_directory'] = WORKING_DIR

    fn = working_dir_dict[function_name]
    function_result = fn(**function_arguments)
    return types.Content(
        role="tool",
        parts=[
            types.Part.from_function_response(
                name=function_name,
                response={"result": function_result},
            )
        ],
    )