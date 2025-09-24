#include <opencv2/opencv.hpp>

int main() {
    cv::VideoCapture cap("rtsp://admin:123456@192.168.1.16:554/stream1");

    if (!cap.isOpened()) {
        std::cerr << "Error: Could not open camera stream." << std::endl;
        return -1;
    }

    while (true) {
        cv::Mat frame;
        cap >> frame; // Read a new frame from the camera

        if (frame.empty()) {
            std::cerr << "Error: Blank frame grabbed." << std::endl;
            break;
        }

        cv::imshow("Camera", frame);

        // Press 'q' on the keyboard to exit the loop
        if (cv::waitKey(1) == 'q') {
            break;
        }
    }

    cap.release(); // Release the camera
    cv::destroyAllWindows(); // Close all OpenCV windows

    return 0;
}