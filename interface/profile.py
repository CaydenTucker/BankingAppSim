class ProfileView:
    # Displays basic profile metadat for the active session

    def __init__(self, auth_service):
        self.auth_service = auth_service

    def show(self, session: dict) -> None:
        # Print the signed in user's ID, usernam, full name, and role
        print(
            f"\nProfile:\n"
            f"  Customer ID : {session['customer_id']}\n"
            f"  Username    : {session['username']}\n"
            f"  Full Name   : {session['full_name']}\n"
            f"  Role        : {session['role']}"
        )