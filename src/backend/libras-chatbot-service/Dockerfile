# Use the official Python image from the Docker Hub
FROM python:3.9-slim

# Set the working directory in the container
WORKDIR /app

# Copy the requirements file into the container
COPY requirements.txt .

# Install the dependencies
RUN pip install --no-cache-dir -r requirements.txt

# Copy the rest of the application code into the container
COPY . .

# Command to run the application
CMD ["uvicorn", "main:app", "--port", "8000"]

# To build the Docker image, run the following command in the terminal:
# docker build -t <image_name> .

# To run the Docker container, use:
# docker run -d -p <host_port>:<container_port> <image_name>
