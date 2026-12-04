import hashlib
import hmac
import os

class PasswordManager:
    def __init__(self, iterations: int = 200_000):
        self.iterations = iterations
    def hash_password(self, plain_password: str) -> str:
        # Generate a random 16-byte salt to make each password hash unique
        salt = os.urandom(16)
        # Convert the password to bytes and hash
        # The salt and iteration count help protect against brute-force attacks 
        dk = hashlib.pbkdf2_hmac("sha256", plain_password.encode("utf-8"), salt, self.iterations)
        # Return the iteration count, salt, and derived hash as a string
        # Hexadeccimal encoding makes the bianry salt and hash easier to store
        return f"{self.iterations}${salt.hex()}"
    def verify_password(self, plain_password: str, stored_hash: str) -> bool:
        # Verify a candidate password in constant time using the stored iteration count and salt
        try:
            iters_str, salt_hex, digest_hex = stored_hash.split("$") # split the stored hash into its three components
            iters = int(iters_str) # convert the iteration count back into an integer
            # Convert the hexadecimal salt and hash back into bytes 
            salt = bytes.fromhex(salt_hex)
            expected = bytes.fromhex(digest_hex)
        except ValueError:
            return False 
        # Hash the candidate password using the same algorith,
        # salt, and iteration count used when the original hash was created 
        candidate = hashlib.pbkdf2_hmac("sha256", plain_password.encode("utf-8"), salt, iters)
        # compare new hash with the stored hash
        return hmac.compare_digest(candidate, expected)