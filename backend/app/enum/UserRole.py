from enum import Enum


class UserRole(str, Enum):
    ADMIN = "admin"
    USER = "user"

    @property
    def label(self) -> str:
        labels = {
            self.ADMIN: "Admin",
            self.USER: "User",
        }
        return labels.get(self, "Unknown")
