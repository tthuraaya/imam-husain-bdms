# Al Husain Blood Donation Management System

A full-stack Blood Donation Management System designed to streamline donor registration, queue management, staff operations, and donation tracking. The system includes an AI-powered wait time prediction engine that continuously improves using historical attendance data.

## Features

### Authentication and Authorization

* JWT-based authentication
* Role-based access control
* Secure password hashing with bcrypt
* Donor self-registration
* Staff accounts for doctors, volunteers, and administrators

### Queue Management

* Live donor queue tracking
* Public queue display accessible without login
* Automatic queue updates
* AI-generated estimated waiting times
* Real-time wait time recalculation as the queue changes

### AI Wait Time Prediction

* Machine learning regression model for wait time estimation
* Uses historical attendance data to improve prediction accuracy
* Cold-start support using default estimates when limited data is available
* Tracks predicted and actual waiting times
* Continuously improves as additional donation data is collected

### Dashboards

**Donor Dashboard**

* View current queue status
* AI-estimated waiting time
* Donation history

**Doctor Dashboard**

* Manage donor progression
* View donation statistics
* Monitor AI prediction accuracy

**Volunteer Dashboard**

* Manage donor check-in
* Queue management
* View operational statistics

### Analytics

* Donation trends
* Eligibility breakdown
* AI prediction accuracy over time

## Technologies Used

### Backend

* Python
* FastAPI
* PostgreSQL
* SQLAlchemy
* JWT Authentication
* bcrypt
* scikit-learn

### Frontend

* HTML
* CSS
* JavaScript

### Artificial Intelligence

* Linear Regression
* Historical attendance analysis
* Queue prediction engine

## Installation

Install the required Python dependencies, create the PostgreSQL database using the provided SQL file, configure the database environment variables if necessary, start the FastAPI backend, and serve the frontend using any static web server.

## User Roles

| Role          | Access                                         |
| ------------- | ---------------------------------------------- |
| Donor         | Registration, queue tracking, donation history |
| Doctor        | Donor management and analytics                 |
| Volunteer     | Queue management and donor check-in            |
| Administrator | Full system access                             |

The public queue board can be accessed without authentication.

## AI Wait Time Prediction

The AI prediction engine estimates donor waiting times by analyzing historical attendance records, current queue congestion, and the remaining donation stages. Predictions are recalculated whenever donors move through the queue, and predicted times are compared with actual waiting times to continuously improve the model's accuracy.

## Project Structure

* Backend API
* Frontend interface
* AI prediction module
* Database schema
* Authentication system
* Dashboard pages

## License

This project was developed for educational purposes.
