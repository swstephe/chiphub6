# Microservice Basis

I want to greatly reduce the complexity of these microservices:

```yaml
microservices:
  contact:
    model:
      Contact:
        id: int
			  name: str
        email: str
        created_at: datetime
        updated_at: datetime | None = None
    operations:
			- contact_create
			- contact_get
			- contact_list(search)
			- contact_update
			- contact_delete
  doc:
    model:
      Doc:
         id: int
         title: str
				 path: str
				 created_at: datetime
				 updated_at: datetime | None = None
    operations:
			- doc_create
			- doc_get
			- doc_list(search)
			- doc_update
			- doc_delete
  event:
    model:
      Event:
        id: int
        title: str
				description: str | None = None
        start: datetime
				end: datetime
				created_at: datetime
				updated_at: datetime | None = None
			EventAttendees:
			  event: Event
        attendee: Contact
				status: "tentative" | "accepted" | "declined" = "tenative"
    operations:
			- event_create
			- event_get
			- event_list(search)
			- event_update
			- event_respond
			- event_delete
  message:
		model:
		  Message:
			  id: int
				title: str
				path: str
				sender: Contact
				sent: bool = False
				sent_at: datetime
				created_at: datetime
				updated_at: datetime
			MessageRecipient:
				message: Message
				recipient: Contact
				kind: "to" | "cc" | "bcc"
    operations:
			- message_create
			- message_get
			- message_list(search)
			- message_update
			- message_send
			- message_delete
  todo:
		model:
      Item:
        id: int
			  item: str | None = None
        done: bool = False
        completed_at: datetime | None = None
        created_at: datetime
        updated_at: datetime | None = None
    operations:
			- todo_create
			- todo_get
			- todo_list(search)
			- todo_update
			- todo_complete
			- todo_delete
```
