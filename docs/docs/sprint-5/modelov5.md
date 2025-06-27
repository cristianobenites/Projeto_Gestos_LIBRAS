{
    "position": 5,
    "label": "Sprint 5",
    "collapsible": true,
    "collapsed": false,
    "className": "red",
    "link": {
      "type": "generated-index",
      "title": "Overview Sprint 5"
    }
  }

## Data Augmentation: Experimentation and Limitations

During this sprint, we focused on applying **data augmentation** techniques—such as rotation and dimensional transformations—to increase the size and variability of the training dataset. This strategy aimed to enhance the model's generalization ability, particularly in recognizing gestures performed at different angles or by different users.

However, the implementation faced critical performance issues:

- **Excessive Processing Time**: The combination of data augmentation and training extended the runtime significantly—each taking around **2 hours** when using only a CPU.
- **High Computational Load**: Even with minor augmentation parameters, the resulting dataset was computationally demanding, causing memory overhead and system slowdown during training.
- **Infrastructure Limitations**: Due to the use of limited computing resources (Google Colab with CPU), the experiment proved inefficient and unsustainable for further development.

## Key Takeaway

While theoretically promising, the current hardware setup was not sufficient to benefit from data augmentation. A more powerful environment is required to fully evaluate its potential without compromising training time and system responsiveness.

## Planned Optimizations

To address the above constraints, the following actions were defined as **next steps**:

- **Migration to Inteli's Server Infrastructure**: Leverage more powerful computing resources available at the institution for both data augmentation and model training.
- **Parameter Tuning**: Adjust augmentation parameters to balance performance and variability without overwhelming the system (e.g., reducing zoom and rotation ranges, decreasing augmentation batch sizes).

---

## AWS Integration: First Steps Toward Deployment

Another notable milestone in this sprint was the **implementation of image upload and retrieval via AWS S3**, integrated with a custom backend:

- **Bucket Creation and Setup**: An AWS S3 bucket was successfully configured through **AWS Academy**, ensuring basic access and permission policies.
- **Backend Development**: A dedicated API was developed in **Kotlin with Spring Boot** to handle image uploads and responses. This paves the way for a scalable and decoupled architecture.
- **Initial Tests Successful**: Image storage and retrieval were validated using mock uploads, ensuring that the system can communicate with the cloud infrastructure reliably.

This marks the beginning of deployment-readiness for the Libras recognition system, enabling integration with mobile or web clients in future sprints.

---

## Summary of Sprint Outcomes

| Component                  | Status            | Notes                                                                 |
|---------------------------|-------------------|-----------------------------------------------------------------------|
| Data Augmentation         | ❌ Not feasible    | Too heavy for current CPU; deferred to next sprint using new infra   |
| AWS Integration           | ✅ Completed       | Kotlin + Spring Boot API functional with AWS S3                      |
| Model Training (V3)       | ⚠️ In progress     | Dependent on improved dataset and processing pipeline                |
