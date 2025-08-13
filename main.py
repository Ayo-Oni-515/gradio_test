import gradio as gr
import requests

API_URL = "https://n2k3x7oqy1j5tt-8000.proxy.runpod.net/chatbot"


def send_to_api(user_id, role, session_id, message):
    """Sends user message to your API with the required schema"""
    payload = {
        "user_id": user_id,
        "role": role,
        "session_id": session_id,
        "prompt": message
    }

    print(f"Sending to API: {API_URL}")
    print(f"Payload: {payload}")

    try:
        response = requests.post(API_URL, json=payload, timeout=30)
        print(f"Response status code: {response.status_code}")
        print(f"Response headers: {dict(response.headers)}")

        response.raise_for_status()

        # Try to parse JSON response
        try:
            response_data = response.json()
            print(f"Response JSON: {response_data}")

            # Check for different possible response keys
            if "reply" in response_data:
                return response_data["reply"]
            elif "response" in response_data:
                return response_data["response"]
            elif "message" in response_data:
                return response_data["message"]
            elif "content" in response_data:
                return response_data["content"]
            else:
                return f"API returned data but no recognized reply field. Full response: {response_data}"

        except ValueError as json_error:
            # If JSON parsing fails, return the raw text
            response_text = response.text
            print(f"JSON parsing failed: {json_error}")
            print(f"Raw response text: {response_text}")
            return f"API returned non-JSON response: {response_text}"

    except requests.exceptions.Timeout:
        return "API request timed out (30 seconds). The server might be slow or down."
    except requests.exceptions.ConnectionError:
        return "Cannot connect to API. Please check if the server is running and the URL is correct."
    except requests.exceptions.HTTPError as e:
        return f"HTTP Error {response.status_code}: {response.text}"
    except requests.exceptions.RequestException as e:
        return f"API Connection Error: {str(e)}"
    except Exception as e:
        return f"Unexpected API Error: {str(e)}"


def chat_function(message, history, user_id, role, session_id):
    """Function to handle chat messages"""
    # Validate inputs
    if not user_id or not user_id.strip():
        return "Please enter a User ID"
    if not role or not role.strip():
        return "Please enter a Role"
    if not session_id or not session_id.strip():
        return "Please enter a Session ID"

    # Send to API
    reply = send_to_api(user_id.strip(), role.strip(), session_id.strip(), message)
    return reply


with gr.Blocks(title="Chatbot") as demo:
    gr.Markdown("## 🗨️ Chatbot Interface")

    # Instructions
    gr.Markdown("Please fill in your credentials below before starting the chat:")

    # User metadata inputs
    with gr.Row():
        user_id = gr.Textbox(
            label="User ID", 
            placeholder="Enter your user ID",
            value=""
        )
        role = gr.Textbox(
            label="Role", 
            placeholder="Enter your role",
            value=""
        )
        session_id = gr.Textbox(
            label="Session ID", 
            placeholder="Enter session ID",
            value=""
        )

    # Chat Interface
    chat = gr.ChatInterface(
        fn=chat_function,
        type='messages',
        additional_inputs=[user_id, role, session_id],
        chatbot=gr.Chatbot(height=500, type='messages'),
        textbox=gr.Textbox(
            placeholder="Type your message here...", 
            show_label=False
        ),
        title="Chat with AI",
        description="Make sure to fill in your User ID, Role, and Session ID above before chatting."
    )

if __name__ == "__main__":
    demo.launch(share=True)
