import asyncio
import random
import string
import re
from src.utils.urls import get_query_params, get_query_param_names, update_query_param
from src.http_handler import HTTPHandler
from src.reflection import Reflection

class Scanner:
    _DEFAULT_PARAM_CHUNK_SIZE = 50
    _PROBE_PAYLOAD = "\"xx'yy</imG"

    @classmethod
    def _generate_payload(cls):
        random_str = ''.join(random.choices(string.ascii_letters + string.digits, k=8))
        return f"{cls._PROBE_PAYLOAD}{random_str}"

    @classmethod
    def _detect_mass_reflection(cls, reflections, param_count):
        # NOTE: Some targets will reflect the URL in their HTML
        #       response. Therefore, we can omit most reflections.
        if not reflections:
            return reflections
        
        if len(reflections) >= param_count // 2:
            return [reflections[0]]
        
        return reflections

    @classmethod
    async def _scan_url(cls, url, params):
        payload_url = url
        payload_to_param = {}

        # Inject query parameters
        for param in params:
            payload = cls._generate_payload()
            payload_to_param[payload] = param
            payload_url = update_query_param(payload_url, param, payload)
            
        # Send payload
        try:
            response = await HTTPHandler.send_request(url=payload_url,method="get")
        except:
            return []

        # Find any input reflections in response
        reflections = []
        if response and response.get("text"):
            for payload, param in payload_to_param.items():
                # NOTE: The reason for removing reflections with
                #       a "\" is due to this being a good indication
                #       of input sanitization.
                pattern = r"(?<!\\)" + re.escape(payload)
                if re.search(pattern, response["text"], re.IGNORECASE):
                    reflections.append(Reflection(url, param, payload))
        
        return reflections
    
    @classmethod
    async def scan_url(cls, url, hidden_params=None, param_chunk_size=None):
        if hidden_params is None:
            hidden_params = []

        if param_chunk_size is None:
            param_chunk_size = cls._DEFAULT_PARAM_CHUNK_SIZE

        # Combine "exposed" and "hidden" query parameters
        params = list(set(get_query_param_names(url)).union(hidden_params))

        # Calculate query parameter chunks based on param_chunk_size
        param_chunks = [params[i:i+param_chunk_size] for i in range(0, len(params), param_chunk_size)]

        # Scan each chunk
        tasks = [cls._scan_url(url, chunk) for chunk in param_chunks]
        chunk_reflections = await asyncio.gather(*tasks)
        
        # Flatten list
        reflections = [reflection for chunk in chunk_reflections if chunk for reflection in chunk]

        # Detect and correct mass reflection
        return cls._detect_mass_reflection(reflections, len(params))

    @classmethod
    async def scan_urls(cls, urls, hidden_params=None, param_chunk_size=None):
        # Cheap attempt to avoid rate-limit / DoS
        random.shuffle(urls)

        # Scan url(s)
        tasks = [cls.scan_url(url, hidden_params, param_chunk_size) for url in urls]
        reflections_per_url = await asyncio.gather(*tasks)

        # Flatten list
        return [reflection for reflections_for_url in reflections_per_url for reflection in reflections_for_url if reflection]
