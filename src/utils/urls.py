from urllib.parse import urlparse, urlunparse, urlencode, parse_qs

def get_query_params(url):
    parsed_url = urlparse(url)
    return parse_qs(parsed_url.query)

def get_query_param_names(url):
    return list(get_query_params(url).keys())

def update_query_param(url, query_param, value):
    url_parts = urlparse(url)
    query_params = parse_qs(url_parts.query)

    query_params[query_param] = value

    updated_query_params = urlencode(query_params, doseq=True)
    updated_url = url_parts._replace(query=updated_query_params).geturl()

    return updated_url

def normalise_url(url):
    """
    Normalises the url by removing query parameter values.

    Parameters:
        url (str): The url to be normalised.
        
    Returns:
        str: The normalised url.
    """
    parsed_url = urlparse(url)
    
    cleared_query_string = urlencode({key: '' for key in parse_qs(parsed_url.query)})
    
    return urlunparse((
        parsed_url.scheme,
        parsed_url.netloc,
        parsed_url.path,
        parsed_url.params,
        cleared_query_string,
        parsed_url.fragment,
    ))

def filter_duplicate_urls(urls):
    """
    Removes duplicate urls from input list.

    Parameters:
        urls (list): List that contains urls with potential duplicates.

    Returns:
        list: List with all duplicate urls removed.
    """
    seen_cleared_urls = set()
    unique_urls = []

    for url in urls:
        cleared_url = normalise_url(url)
        if cleared_url not in seen_cleared_urls:
            seen_cleared_urls.add(cleared_url)
            unique_urls.append(url)

    return unique_urls
