from api.APITest import APITest

class UserAPITest(APITest):
    def test(self):
        self.get_user_count_api_test()

    def get_user_count_api_test(self):
        response = self.request("GET", "users/count")
        print(response.json())