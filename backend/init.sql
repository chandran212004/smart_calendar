-- Initialize the smart_calendar database
-- Note: Database is created by Docker environment variables

-- Create extensions if needed
-- CREATE EXTENSION IF NOT EXISTS "uuid-ossp";

-- Insert default email templates (will be executed after tables are created)
INSERT INTO email_templates (name, template_type, language, subject_template, content_template) VALUES
('Meeting Invitation', 'invitation', 'en', 'Invitation: {event_title}', 
'<h2>You are invited to: {event_title}</h2>
<p><strong>Date & Time:</strong> {start_time} - {end_time}</p>
<p><strong>Location:</strong> {location}</p>
<p><strong>Description:</strong> {description}</p>
<p>Please confirm your attendance.</p>
<p>Best regards,<br>{organizer_name}</p>'),

('Meeting Reminder', 'reminder', 'en', 'Reminder: {event_title}',
'<h2>Reminder: {event_title}</h2>
<p>This is a friendly reminder about your upcoming meeting.</p>
<p><strong>Date & Time:</strong> {start_time} - {end_time}</p>
<p><strong>Location:</strong> {location}</p>
<p>See you there!</p>
<p>Best regards,<br>{organizer_name}</p>'),

('Follow-up', 'follow_up', 'en', 'Follow-up: {event_title}',
'<h2>Thank you for attending: {event_title}</h2>
<p>Thank you for your participation in our meeting.</p>
<p>If you have any questions or follow-up items, please don''t hesitate to reach out.</p>
<p>Best regards,<br>{organizer_name}</p>')

ON CONFLICT (name, template_type, language) DO NOTHING;
