create database bca;
use bca;
create table uim_emp(
emp_id varchar(10) primary key,
emp_name char(25) not null,
emp_dno int,
emp_doj date,
emp_salary decimal(8,2),
emp_email_id varchar(30),
emp_cno char(12));
ALTER TABLE uim_emp DROP COLUMN emp_address;
desc uim_emp;
insert into uim_emp values
('UU1001', 'Kunika', 111, '2024-05-16', 500000.45, 'kunika1234@gmail.com', '919190683387'),
('UU1002', 'mahi', 111, '2024-05-16', 500000.45, 'mahi1234@gmail.com', '919190683237'),
('UU1003', 'aryan', 111, '2023-09-18', 500000.45, 'aryan1234@gmail.com', '9592929295'),
('UU1004', 'mohit rana', 222, '2023-10-05', 450000.45, 'mohitrana1234@gmail.com', '919190656987'),
('UU1005', 'mohit chauhan', 222, '2025-11-18', 450000.45, 'mohitchauhan1234@gmail.com', '915689456987'),
('UU1006', 'viney', 333, '2022-04-20', 400000.45, 'viney1234@gmail.com', '915689456982'),
('UU1007', 'pintu', 333, '2023-05-23', 400000.89, 'pintu@gmail.com', '912356487956'),
('UU1008', 'palak', 444, '2025-07-22', 400000.45, 'palak@gmail.com', '915569875432'),
('UU1009', 'sana', 444, '2025-03-02', 400000.45, 'sana@gmail.com', '915569889432'),
('UU1010', 'manya', 555, '2021-08-04', 700000.45, 'manya@gmail.com', '915562346132');
select*from uim_emp;
alter table uim_emp add emp_address varchar(30);
update uim_emp set emp_address ='Delhi' where emp_id = 'UU1001';
update uim_emp set emp_address ='Mumbai' where emp_id = 'UU1002';
update uim_emp set emp_address ='Pune' where emp_id = 'UU1003';
update uim_emp set emp_address ='Chandigarh' where emp_id = 'UU1004';
update uim_emp set emp_address ='Noida' where emp_id = 'UU1005';
update uim_emp set emp_address ='Lucknow' where emp_id = 'UU1006';
update uim_emp set emp_address ='Jaipur' where emp_id = 'UU1007';
update uim_emp set emp_address ='Hyderabad' where emp_id = 'UU1008';
update uim_emp set emp_address ='Bangalore' where emp_id = 'UU1009';
update uim_emp set emp_address ='Kolkata' where emp_id = 'UU1010';
select*from uim_emp;
alter table uim_emp drop column emp_doj;
alter table uim_emp modify emp_cno char(14);
desc uim_emp;
rename table uim_emp to emp_details;
truncate table emp_details;
drop table emp_details;