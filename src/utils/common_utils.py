import time
import pickle
import base64
import random
import logging
import functools
from textwrap import dedent
# IPython imports commented out - not needed for script execution
# from IPython.display import Markdown, HTML, display
# Removed botocore.exceptions import - not needed for local LLM
# Using generic Exception instead of ClientError
class ClientError(Exception):
    """Generic client error for local LLM operations"""
    pass

logging.basicConfig()
logger = logging.getLogger('retry-bedrock-invocation')
logger.setLevel(logging.INFO)

def retry(total_try_cnt=5, sleep_in_sec=5, retryable_exceptions=(ClientError,)):
    def decorator(func):
        @functools.wraps(func)
        def wrapper(*args, **kwargs):
            for cnt in range(total_try_cnt):
                logger.info(f"trying {func.__name__}() [{cnt+1}/{total_try_cnt}]")
                try:
                    result = func(*args, **kwargs)
                    logger.info(f"in retry(), {func.__name__}() returned '{result}'")
                    if result: return result
                except retryable_exceptions as e:
                    # Throttling 에러인지 확인
                    if isinstance(e, ClientError):
                        error_code = e.response['Error']['Code']
                        if error_code == 'ThrottlingException':
                            logger.info(f"in retry(), {func.__name__}() raised ThrottlingException")
                            time.sleep(sleep_in_sec)
                            continue
                    logger.info(f"in retry(), {func.__name__}() raised retryable exception '{e}'")
                    pass
                except Exception as e:
                    logger.info(f"in retry(), {func.__name__}() raised {e}")
                    raise e
                time.sleep(sleep_in_sec)
            logger.info(f"{func.__name__} finally has been failed")
        return wrapper
    return decorator

def to_pickle(obj, path):

    with open(file=path, mode="wb") as f:
        pickle.dump(obj, f)

    print (f'To_PICKLE: {path}')
    
def load_pickle(path):
    
    with open(file=path, mode="rb") as f:
        obj=pickle.load(f)

    print (f'Load from {path}')

    return obj

def to_markdown(obj, path):

    with open(file=path, mode="w") as f:
        f.write(obj)

    print (f'To_Markdown: {path}')
    
def print_html(input_html):
    """Print HTML content - for script execution, just print as is"""
    print(input_html)
    
def get_message_from_string(role, string, imgs=None):
    """Create message in OpenAI format - content is a string, not a list"""
    
    # In OpenAI format, content is just a string
    # If there are images, we need to handle them differently
    # For now, we'll just use the text content
    message = {
        "role": role,
        "content": dedent(string)  # OpenAI format: content is a direct string
    }
    
    # Note: Image handling would need special consideration in OpenAI format
    # For now, we're focusing on text messages
    if imgs is not None and len(imgs) > 0:
        # Log warning about images not being handled
        print(f"Warning: Image handling not implemented for OpenAI format")
    
    return message

def _message_format(role, message):

    if role == "user":
         message_format = {
            "role": "user",
            "content": [{"text": dedent(message)}]
        }
    elif role == "assistant":

        message_format = {
            "role": "assistant",
            'content': [{'text': dedent(message)}]
        }

    return message_format
    
    
def _png_to_bytes(file_path):
    """Convert a PNG file to binary data and base64 string.

    Args:
        file_path: Path to the PNG file.

    Returns:
        tuple: (binary_data, base64_string) or error message.
    """
    try:
        with open(file_path, "rb") as image_file:
            # Read file in binary mode
            binary_data = image_file.read()

            # Encode binary data to base64
            base64_encoded = base64.b64encode(binary_data)

            # Decode bytes to string
            base64_string = base64_encoded.decode('utf-8')

            return binary_data, base64_string

    except FileNotFoundError:
        print ("Error: 파일을 찾을 수 없습니다.")
    except Exception as e:
        print (f"Error: {str(e)}")


