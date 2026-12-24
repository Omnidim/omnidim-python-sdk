from typing import Any, Dict, Optional



class Agent():
    def __init__(self, client):
        """
        Initialize the Agent client with a reference to the main API client.
        
        Args:
            client: The main API client instance.
        """
        self.client = client

    def list(self, page=1, page_size=30):
        """
        Get all agents for the authenticated user.
        
        Args:
            page (int): Page number for pagination (default: 1).
            page_size (int): Number of items per page (default: 30).
            
        Returns:
            dict: Response containing the list of agents.
        """
        params = {
            'pageno': page,
            'pagesize': page_size
        }
        return self.client.get("agents", params=params)
    
    def get(self, agent_id):
        """
        Get a specific agent by ID.
        
        Args:
            agent_id (int): The ID of the agent to retrieve.
            
        Returns:
            dict: Response containing the agent details.
        """
        return self.client.get(f"agents/{agent_id}")
    
    def create(self, name, context_breakdown, welcome_message=None, call_type=None,
               is_interruption_allowed=None, is_welcome_message_dynamic=None,
               is_welcome_message_interruption=None, transcriber=None, model=None,
               voice=None, web_search=None, post_call_actions=None, filler=None,
               background_track=None, voicemail=None, end_call=None, timezone=None,
               **kwargs):
        """
        Create a custom agent with the provided configuration and optional parameters.

        Args:
            name (str): Name for the agent.
            context_breakdown (list): List of context breakdowns, each containing:
                - title (str): Title of the section
                - body (str): Instructions/context for the section
                - is_enabled (bool): Whether this block is active
            welcome_message (str, optional): The initial message spoken by the agent.
            call_type (str, optional): 'Incoming' or 'Outgoing'.
            is_interruption_allowed (bool, optional): Allow user to interrupt the agent.
            is_welcome_message_dynamic (bool, optional): Generate dynamic welcome message.
            is_welcome_message_interruption (bool, optional): Allow interruption during welcome.
            transcriber (dict, optional): Transcriber configuration.
                - provider (str): 'whisper', 'deepgram_stream', 'Cartesia', 'Sarvam', 'Azure', 'Soniox'
                - silence_timeout_ms (int): Silence timeout in ms.
                - should_apply_noise_reduction (bool): Apply noise reduction.
            model (dict, optional): LLM configuration.
                - model (str): 'gpt-4o', 'gpt-4o-mini', 'claude-3-5-sonnet-latest', 'gemini-2.5-flash', etc.
                - temperature (float): LLM temperature.
            voice (dict, optional): Voice configuration.
                - provider (str): 'deepgram', 'google', 'eleven_labs', 'cartesia', 'playht', 'openAI', 'sarvam', etc.
                - voice_id (str): Provider-specific voice ID.
                - speech_speed (float): Speed multiplier.
            web_search (dict, optional): Web search configuration.
                - enabled (bool): Enable live web search.
                - provider (str): Default 'DuckDuckGo'.
            post_call_actions (dict, optional): Post call webhooks/emails.
                - email (dict): {'enabled': bool, 'recipients': list, 'include': ['summary', 'extracted_variables', 'fullConversation', 'sentiment'], 'extracted_variables': [{'key': str, 'prompt': str}]}
                - webhook (dict): {'enabled': bool, 'include': list}
            filler (dict, optional): Filler audio injection.
                - enabled (bool): Enable fillers (e.g. "hmm", "let me check").
                - after_sec (float): Seconds of silence before injecting filler.
            background_track (dict, optional): Ambient background noise/track configuration.
                - enabled (bool): Enable background track.
                - name (str): Track name (e.g. 'office_ambience', 'cafe_noise', 'street_traffic').
                - volume (float): Volume level from 0.0 to 1.0 (default 0.2).
            voicemail (dict, optional): Voicemail detection configuration for outbound calls.
                - enabled (bool): Detect voicemail/answering machines.
                - message (str): Message to leave on voicemail.
            end_call (dict, optional): End call logic/messages configuration.
                - enabled (bool): Allow the agent to hang up proactively.
                - condition (str): Prompt condition for ending the call.
                - message (str): Final message to speak before hanging up.
            timezone (str, optional): IANA timezone for this agent, e.g. 'Asia/Kolkata'.
                Sets the local date and time the agent works with during calls.
                If not set, the account timezone is used as fallback.
            **kwargs: Additional optional parameters.

        Returns:
            dict: Response from the API containing agent details.

        Raises:
            ValueError: If required fields are missing or invalid.
        """
        # Validate required inputs
        if not isinstance(name, str):
            raise ValueError("name must be a string.")
        if not isinstance(context_breakdown, list) or not all(
            isinstance(context, dict) and 'title' in context and 'body' in context
            for context in context_breakdown
        ):
            raise ValueError(
                "context_breakdown must be a list of dictionaries with 'title' and 'body'."
            )

        # Prepare the data payload
        data = {
            "name": name,
            "context_breakdown": context_breakdown,
        }
        
        # Add explicitly defined optional parameters if they are provided
        if welcome_message is not None: data["welcome_message"] = welcome_message
        if call_type is not None: data["call_type"] = call_type
        if is_interruption_allowed is not None: data["is_interruption_allowed"] = is_interruption_allowed
        if is_welcome_message_dynamic is not None: data["is_welcome_message_dynamic"] = is_welcome_message_dynamic
        if is_welcome_message_interruption is not None: data["is_welcome_message_interruption"] = is_welcome_message_interruption
        if transcriber is not None: data["transcriber"] = transcriber
        if model is not None: data["model"] = model
        if voice is not None: data["voice"] = voice
        if web_search is not None: data["web_search"] = web_search
        if post_call_actions is not None: data["post_call_actions"] = post_call_actions
        if filler is not None: data["filler"] = filler
        if background_track is not None: data["background_track"] = background_track
        if voicemail is not None: data["voicemail"] = voicemail
        if end_call is not None: data["end_call"] = end_call
        if timezone is not None: data["timezone"] = timezone

        # Include any additional kwargs
        data.update(kwargs)

        return self.client.post("agents/create", data=data)
    
    def update(self, agent_id, data):
        """
        Update an existing agent.
        
        Args:
            agent_id (int): The ID of the agent to update.
            data (dict): The updated agent data.
            
        Returns:
            dict: Response containing the updated agent details.
        """
        return self.client.put(f"agents/{agent_id}", data=data)
    
    def delete(self, agent_id):
        """
        Delete an agent.

        Args:
            agent_id (int): The ID of the agent to delete.

        Returns:
            dict: Response indicating success or failure.
        """
        return self.client.delete(f"agents/{agent_id}")

    def list_versions(self, agent_id, pageno=1, pagesize=30, search=None, kind=None):
        """
        Get the version history for an agent.

        Args:
            agent_id (int): The ID of the agent.
            pageno (int): Page number for pagination (default: 1).
            pagesize (int): Number of items per page (default: 30).
            search (str, optional): Filter versions by name/note search term.
            kind (str, optional): Filter versions by kind (e.g. 'manual', 'auto').

        Returns:
            dict: Response containing the list of versions.
        """
        params = {
            'pageno': pageno,
            'pagesize': pagesize,
            'search': search,
            'kind': kind
        }
        return self.client.get(f"agents/{agent_id}/versions", params=params)

    def save_version(self, agent_id, name, note=None):
        """
        Save the current state of an agent as a new version.

        There is a per-agent limit on versions created through the API; once it
        is reached this returns a 409 until an old version is deleted. Versions
        saved from the dashboard are not limited.

        Args:
            agent_id (int): The ID of the agent.
            name (str): Name for the saved version.
            note (str, optional): Note describing the version.

        Returns:
            dict: Response containing the saved version details.
        """
        data = {
            "name": name
        }
        if note is not None: data["note"] = note

        return self.client.post(f"agents/{agent_id}/versions", data=data)

    def diff_version(self, agent_id, version_number, against=None):
        """
        Get the diff for an agent version.

        Args:
            agent_id (int): The ID of the agent.
            version_number (int): The version number to diff.
            against (optional): What to compare against. Omit or "previous" for
                the version before this one (the default: what changed in this
                version). "current" for the agent's live config. A version
                number to compare with that version.

        Returns:
            dict: Response containing the version diff.
        """
        params = {}
        if against is not None: params["against"] = against

        return self.client.get(f"agents/{agent_id}/versions/{version_number}/diff", params=params)

    def restore_version(self, agent_id, version_number):
        """
        Restore an agent to a previous version.

        Args:
            agent_id (int): The ID of the agent.
            version_number (int): The version number to restore.

        Returns:
            dict: Response containing the restored agent details.
        """
        return self.client.post(f"agents/{agent_id}/versions/{version_number}/restore")

    def delete_version(self, agent_id, version_number):
        """
        Delete a saved agent version.

        Args:
            agent_id (int): The ID of the agent.
            version_number (int): The version number to delete.

        Returns:
            dict: Response indicating success or failure.
        """
        return self.client.delete(f"agents/{agent_id}/versions/{version_number}")

    def rename_version(self, agent_id, version_number, name=None, note=None):
        """
        Rename or update the note on a saved agent version.

        Args:
            agent_id (int): The ID of the agent.
            version_number (int): The version number to update.
            name (str, optional): New name for the version.
            note (str, optional): New note for the version.

        Returns:
            dict: Response containing the updated version details.
        """
        data = {}
        if name is not None: data["name"] = name
        if note is not None: data["note"] = note

        return self.client.patch(f"agents/{agent_id}/versions/{version_number}", data=data)

    def list_post_call_actions(self, agent_id, user_id=None):
        """
        List the post-call actions of an agent.

        Args:
            agent_id (int): The ID of the agent.
            user_id (int): Reseller accounts only, names the client to act on.
                Omit it to act on your own account (optional).

        Returns:
            dict: Response containing the post-call actions.
        """
        params = {'user_id': user_id} if user_id is not None else None
        return self.client.get(f"agents/{agent_id}/post-call-actions", params=params)

    def add_post_call_action(self, agent_id, type, idempotency_key=None, **fields):
        """
        Add one post-call action to an agent. The agent's other actions are not changed.

        Args:
            agent_id (int): The ID of the agent.
            type (str): The channel: email, webhook, omni_crm, cloud_whatsapp, workflow,
                google_sheets, slack, salesforce, hubspot or zoho_bigin.
            idempotency_key (str): Any unique string. A retry with the same key and
                body adds nothing new (optional).
            **fields: The fields of that channel and the shared ones, such as
                recipients, url, integration_id, include, extracted_variables,
                trigger_call_statuses or user_id (reseller accounts only).

        Returns:
            dict: Response containing the added action.

        Raises:
            ValueError: If type is not provided.
        """
        if not type:
            raise ValueError("type is required.")

        data = {'type': type, **fields}
        headers = {"Idempotency-Key": idempotency_key} if idempotency_key else None
        return self.client.post(f"agents/{agent_id}/post-call-actions", data=data, headers=headers)

    def update_post_call_action(self, agent_id, action_id, **fields):
        """
        Update a post-call action. Send only the fields to change. The type cannot
        change: delete the action and add a new one.

        Args:
            agent_id (int): The ID of the agent.
            action_id (str): The ID of the action.
            **fields: The fields to change, such as recipients, url, include,
                extracted_variables, trigger_call_statuses or user_id
                (reseller accounts only).

        Returns:
            dict: Response containing the updated action.
        """
        return self.client.patch(f"agents/{agent_id}/post-call-actions/{action_id}", data=fields)

    def delete_post_call_action(self, agent_id, action_id, user_id=None):
        """
        Delete a post-call action.

        Args:
            agent_id (int): The ID of the agent.
            action_id (str): The ID of the action.
            user_id (int): Reseller accounts only, names the client to act on.
                Omit it to act on your own account (optional).

        Returns:
            dict: Response indicating success or failure.
        """
        params = {'user_id': user_id} if user_id is not None else None
        return self.client.delete(f"agents/{agent_id}/post-call-actions/{action_id}", params=params)

    def publish(self, agent_id: int, user_id: Optional[int] = None) -> Dict[str, Any]:
        data = {'user_id': user_id} if user_id is not None else {}
        return self.client.post(f"agents/{agent_id}/publish", data=data)

    def unpublish(self, agent_id: int, user_id: Optional[int] = None) -> Dict[str, Any]:
        data = {'user_id': user_id} if user_id is not None else {}
        return self.client.post(f"agents/{agent_id}/unpublish", data=data)

    def publish_version(self, agent_id: int, version_number: int,
                        user_id: Optional[int] = None) -> Dict[str, Any]:
        data = {'user_id': user_id} if user_id is not None else {}
        return self.client.post(f"agents/{agent_id}/versions/{version_number}/publish", data=data)

    def create_demo_link(self, agent_id: int, name: str, description: Optional[str] = None,
                         user_id: Optional[int] = None) -> Dict[str, Any]:
        data = {'name': name}
        if description is not None:
            data['description'] = description
        if user_id is not None:
            data['user_id'] = user_id
        return self.client.post(f"agents/{agent_id}/demo_links", data=data)
