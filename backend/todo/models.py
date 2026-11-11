from django.db.models import (
    BigAutoField,
    BooleanField,
    CharField,
    DateField,
    DateTimeField,
    ForeignKey,
    Model,
    SET_NULL,
    TextChoices,
    TextField,
)


class TodoListModel(Model):
    class Meta:
        db_table = "todo_list"

    id = BigAutoField(primary_key=True)


class TodoModel(Model):
    class Meta:
        db_table = "todo"

    class Priority(TextChoices):
        NORMAL = "N", "Normal"
        HIGH = "H", "High"
        LOW = "L", "Low"

    id = BigAutoField(primary_key=True)
    title = CharField(max_length=255)
    notes = TextField(blank=True, null=True)
    done = BooleanField(default=False)
    completed_at = DateTimeField(blank=True, null=True)
    due = DateField(blank=True, null=True)
    priority = CharField(max_length=1, choices=Priority.choices, default=Priority.NORMAL)
    todo_list = ForeignKey(TodoListModel, on_delete=SET_NULL, null=True)
    created_at = DateTimeField(auto_now_add=True)
    updated_at = DateTimeField(auto_now=True)
