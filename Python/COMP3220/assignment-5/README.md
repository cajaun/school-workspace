# COMP3220 Assignment 5: Binary Digit Classifier

The notebook classifies handwritten 0 and 1 images from MNIST with three models: a dense TensorFlow network, logistic regression trained with NumPy gradient descent, and a convolutional network.

## Run

```bash
python3 -m pip install -r requirements.txt
python3 -m jupyter notebook
```

Open `digit_classifier_assignment.ipynb` and choose **Kernel → Restart & Run All**. TensorFlow downloads MNIST on the first run. The notebook holds all of its code, so it runs on its own without any other file from this folder.

## Results from the saved run

| Model | Test accuracy | Wrong images (of 2,115) |
|-------|---------------|-------------------------|
| Dense network, 128 and 64 units | 99.95% | 1 |
| Logistic regression with NumPy SGD | 99.95% | 1 |
| Convolutional network | 99.81% | 4 |

The notebook also compares five dense-network settings, with different layer sizes, batch sizes and epoch counts. All five scored between 99.91% and 99.95%.
