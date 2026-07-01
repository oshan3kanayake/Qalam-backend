class SessionManager:
    _current_user: dict = {}
    _permissions: dict = {}

    @classmethod
    def set_session(cls, user_info: dict, permissions: dict):
        """
        Set the active session user and their RBAC permissions.
        permissions dict format: { "module_name": {"can_view": bool, "can_create": bool, ...} }
        """
        cls._current_user = user_info
        cls._permissions = permissions

    @classmethod
    def can(cls, module: str, action: str) -> bool:
        """
        Check if the current user can perform an action on a module.
        action must be one of: 'view', 'create', 'edit', 'delete'
        """
        module_perms = cls._permissions.get(module)
        if not module_perms:
            return False
            
        key = f"can_{action}"
        return bool(module_perms.get(key, False))

    @classmethod
    def get_user(cls) -> dict:
        return cls._current_user

    @classmethod
    def clear(cls):
        cls._current_user = {}
        cls._permissions = {}
