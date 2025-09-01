import aiohttp
import asyncio

class HTTPHandler:
    _semaphore = None

    @classmethod
    def init_semaphore(cls, limit):
        cls._semaphore = asyncio.Semaphore(limit)

    @classmethod
    def is_semaphore_init(cls):
        return cls._semaphore is not None
    
    @staticmethod
    async def send_request(url="", body=None, headers=None, cookies=None, timeout=10, method="get"):
        """
        Sends HTTP request asynchronously using aiohttp.

        Parameters:
            url (str): The URL to send the request to.
            body (dict): Post body data.
            headers (dict): Headers to be used in the request.
            cookies (dict): Cookies to be send in the request.
            timeout (int): Max amount of seconds to wait for a response before closing the connection.
            method (str): HTTP method ("get" or "post").

        Returns:
            dict: Contains 'status_code' and 'text', or None on failure.
        """
        
        if headers is None:
            headers = {
                "User-Agent": "Mozilla/5.0 (Windows NT 10.0; Win64; x64) AppleWebKit/537.36 "
                              "(KHTML, like Gecko) Chrome/131.0.0.0 Safari/537.36"
            }
        
        if body is None:
            body = {}

        timeout_obj = aiohttp.ClientTimeout(total=timeout)

        async def _send_request():
            try:
                async with aiohttp.ClientSession(headers=headers, cookies=cookies, timeout=timeout_obj) as session:
                    if method.lower() == "get":
                        async with session.get(url) as response:
                            text = await response.text()
                            return {
                                "url": url,
                                "status": response.status,
                                "text": text
                            }
                    elif method.lower() == "post":
                        async with session.post(url, data=body) as response:
                            text = await response.text()
                            return {
                                "url": url,
                                "status": response.status,
                                "text": text
                            }
                    else:
                        raise NotImplementedError()
            except:
                return None

        if HTTPHandler.is_semaphore_init():
            async with HTTPHandler._semaphore:
                return await _send_request()
        else:
            return await _send_request()
