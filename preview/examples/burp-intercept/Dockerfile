# OWASP Top 10 training machine: burp-intercept
#
# One copy runs per student. GZCTF/CyberRange passes that student's own flag in the
# GZCTF_FLAG environment variable, so the image itself never holds a flag.
#
# Build:  docker build -t club/burp-intercept:latest .
FROM python:3.13-alpine

COPY app.py /app/app.py

EXPOSE 80
CMD ["python", "/app/app.py"]
