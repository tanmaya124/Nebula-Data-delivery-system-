class PublicParams:
    def __init__(self):
        self.data = b'mock_params'
    def __len__(self):
        return len(self.data)
    def __iter__(self):
        return iter(self.data)

class Token(bytes):
    def __new__(cls, data=b'mock_token_data_32bytes_padding!'):
        return super().__new__(cls, data)

def generate_keypair():
    return b'mock_keypair_data'

def server_setup():
    return PublicParams()

def get_public_params(keypair):
    return PublicParams()

def get_complaint_public_params(keypair):
    return PublicParams()

def load_keypair(path):
    with open(path, 'rb') as f:
        return f.read()

def issue_tokens(public_params, token_requests):
    return [Token() for _ in token_requests]

def sign_token(keypair, token):
    return Token()

def verify_token(keypair, token):
    return True

def redeem_token(public_params, token, message):
    return True

def generate_token(public_params):
    return Token()

def unblind_token(blinded_token, signed_token):
    return Token()
