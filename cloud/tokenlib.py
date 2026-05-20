class PublicParams:
    def __init__(self):
        self.data = b'mock_params'

class Token:
    def __init__(self):
        self.data = b'mock_token'

def server_setup():
    return PublicParams()

def issue_tokens(public_params, token_requests):
    return [Token() for _ in token_requests]

def redeem_token(public_params, token, message):
    return True

def get_public_params(keypair):
    return PublicParams()

def load_keypair(path):
    return b'mock_keypair'
