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


class SprintStatus(str, enum.Enum):
    PLANNED = "PLANNED"
    ACTIVE = "ACTIVE"
    COMPLETED = "COMPLETED"


DEFAULT_SPRINT_STATUS = SprintStatus.PLANNED


class StateCategory(str, enum.Enum):
    TO_DO = "TO_DO"
    IN_PROGRESS = "IN_PROGRESS"
    DONE = "DONE"


DEFAULT_STATE_CATEGORY = StateCategory.TO_DO


class WorkflowStage(str, enum.Enum):
    TODO = "todo"
    READY = "ready"
    IN_PROGRESS = "inprogress"
    IN_REVIEW = "inreview"
    COMPLETED = "completed"
    BLOCKERS = "blockers"
    DONE = "done"


DEFAULT_WORKFLOW_STAGE = WorkflowStage.TODO


STAGE_TO_CATEGORY_MAP = {
    WorkflowStage.TODO: StateCategory.TO_DO,
    WorkflowStage.READY: StateCategory.TO_DO,
    WorkflowStage.IN_PROGRESS: StateCategory.IN_PROGRESS,
    WorkflowStage.IN_REVIEW: StateCategory.IN_PROGRESS,
    WorkflowStage.COMPLETED: StateCategory.DONE,
    WorkflowStage.BLOCKERS: StateCategory.IN_PROGRESS,
    WorkflowStage.DONE: StateCategory.DONE,
}
