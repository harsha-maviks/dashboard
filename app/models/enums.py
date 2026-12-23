import enum


class UserRole(str, enum.Enum):
    ADMIN = "ADMIN"
    PRODUCT_OWNER = "PRODUCT_OWNER"
    SCRUM_MASTER = "SCRUM_MASTER"
    DEVELOPER = "DEVELOPER"


DEFAULT_USER_ROLE = UserRole.DEVELOPER


class WorkItemType(str, enum.Enum):
    EPIC = "EPIC"
    STORY = "STORY"
    TASK = "TASK"
    BUG = "BUG"


DEFAULT_WORK_ITEM_TYPE = WorkItemType.STORY


class WorkItemPriority(str, enum.Enum):
    LOW = "LOW"
    MEDIUM = "MEDIUM"
    HIGH = "HIGH"
    URGENT = "URGENT"


DEFAULT_WORK_ITEM_PRIORITY = WorkItemPriority.MEDIUM
