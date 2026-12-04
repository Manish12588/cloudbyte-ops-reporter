# Deploy Notes

## Which host
The CloudByte ops host, an AWS EC2 instance (Amazon Linux).

## Host address
`<IP>`. Add the IP address of EC2 instance. (Note: The real address is not stored in this repository.)

## Login user
`ec2-user`

## Key File
`~/.ssh/`. Keep the private key file under given folder.

## Key File Permission
Change the permission of .pem file 
`chmod 400 ~/.ssh/cloudbyte-ops.pem`

## Connect to EC2 Instance
Replace `<IP>` with the real address:

    ssh -i ~/.ssh/cloudbyte-ops.pem ec2-user@<IP>

## How to check it worked
The prompt reads `[ec2-user@ip-...]`, with the host's own private address in place of the dots.

## Create the folder on the host
    mkdir /home/ec2-user/ops

## Copy files from the laptop to the host
Run this on the laptop, in the project folder, not on the host. The colon before the path is required:

    scp -i ~/.ssh/cloudbyte-ops.pem cloudbyte_report.py cloudbyte_access.log users.csv ec2-user@<IP>:/home/ec2-user/ops/

## Run the reporter on the host
Run it from inside the ops folder:

    cd /home/ec2-user/ops
    python3 cloudbyte_report.py -v > host-report.txt

## Copy the report from the host to the laptop
Run this on the laptop, from the project folder:

    scp -i ~/.ssh/cloudbyte-ops.pem ec2-user@<IP>:/home/ec2-user/ops/host-report.txt .

## Check the reports match
Run this on the laptop. It should print nothing:

    diff laptop-report.txt host-report.txt

# Scheduler on the host
The scheduler is cron (`cronie`, service `crond`). Installed and started once on the host:

    sudo dnf install -y cronie
    sudo systemctl enable --now crond

## Defined the cron job
In ec2-user's own crontab, Edit it with `crontab -e` and list it with `crontab -l`.

## Scheduled reporter job
The job runs the reporter with `-v` and without `--user`, every day at 07:00 in Kate's time zone, `<Kate's time zone, e.g. Europe/London>`. The `CRON_TZ` line sets the zone for the entry below it:

    CRON_TZ=<Kate's time zone>

    0 7 * * * cd /home/ec2-user/ops && python3 /home/ec2-user/ops/cloudbyte_report.py -v > /home/ec2-user/report.txt 2> /home/ec2-user/cron-report.err
