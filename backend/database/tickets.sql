BEGIN;
CREATE OR REPLACE VIEW public.assistiq_demo_tickets AS
  SELECT ticket_id, employee_id, category, issue, status, created_at
  FROM public.support_tickets WHERE employee_id = 'E102'
  WITH LOCAL CHECK OPTION;
GRANT SELECT, INSERT (employee_id, category, issue)
ON public.assistiq_demo_tickets TO assistiq_user;
COMMIT;
