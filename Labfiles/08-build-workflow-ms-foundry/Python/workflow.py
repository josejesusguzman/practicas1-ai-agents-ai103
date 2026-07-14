import os
from dotenv import load_dotenv

# Add references
from azure.identity import DefaultAzureCredential
from azure.ai.projects import AIProjectClient

load_dotenv()
endpoint = os.environ["PROJECT_ENDPOINT"]

# Connect to the AI Project client
with (
    DefaultAzureCredential() as credential,
    AIProjectClient(endpoint=endpoint, credential=credential) as project_client,
    project_client.get_openai_client() as openai_client,
):

    # Specify the workflow
    workflow = {
        "name": "AgenteTriageSoporte"
    }

    # Create a conversation and run the workflow
    conversation = openai_client.conversations.create()
    print(f"Conversación creada {conversation.id}")

    stream = openai_client.responses.create(
        conversation=conversation.id,
        extra_body={"agent_reference": {"name": workflow["name"], "type": "agent_reference"}},
        input="Start",
        stream=True
    )

    # Process events from the workflow run
    for event in stream:
        if (event.type == "response.completed"):
            response = openai_client.responses.retrieve(event.response.id)
            print(f"{response.output_text}")

    # Clean up resources
    openai_client.conversations.delete(conversation_id=conversation.id)
print("\nConversación eliminada")
