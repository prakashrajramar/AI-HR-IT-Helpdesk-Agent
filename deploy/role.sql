\set ON_ERROR_STOP on
\getenv app_password APP_PASSWORD
CREATE ROLE assistiq_user LOGIN PASSWORD :'app_password';
GRANT CONNECT ON DATABASE assistiq_db TO assistiq_user;
GRANT USAGE ON SCHEMA public TO assistiq_user;
GRANT SELECT (employee_id, department, designation) ON employees TO assistiq_user;
GRANT SELECT ON leave_balances TO assistiq_user;
