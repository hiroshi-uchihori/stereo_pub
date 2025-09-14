gst-launch-1.0 v4l2src device=/dev/video0 ! \
  image/jpeg,width=3840,height=1080,framerate=30/1 ! \
  jpegdec ! videoconvert ! autovideosink
