import requests
from urllib.parse import urljoin

class APITest:
    def __init__(self):
        self.base_url = "http://192.168.1.4:8000/api/"
        self.session = requests.Session()
        self.session.headers.update({
            'User-Agent' : 'Aplikasi/1.0',
            'Accept' : 'application/json',
            'Authorization' : 'Bearer ' + 
            'eyJhbGciOiJIUzI1NiIsInR5cCI6IkpXVCJ9.eyJ1c2VyX2lkIjoiNjk0ZWMzM2U1YzQwODFjZTQ2N2I0M2Q2Iiwicm9sZSI6ImFkbWluIiwiZXhwIjoxNzc2NjA1MDkwfQ.-3dVbY4TyqXyVgKUQZ6Gth2biYtTr0siZmc8P_2Zc78'
        })

    def request(self, method, endpoint, **kwargs):
        # Intercept: Menggabungkan prefix server dengan endpoint
        # urljoin memastikan tidak ada double slash (//) jika salah tulis
        url = urljoin(self.base_url, endpoint)
        
        print(f"[LOG] Melakukan {method} ke: {url}") # Debugging prefix
        return self.session.request(method, url, **kwargs)

    def test():
        pass 