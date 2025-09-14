gst-launch-1.0 v4l2src device=/dev/video0 ! \
  image/jpeg,width=3840,height=1080,framerate=30/1 ! jpegdec ! \
  tee name=t \
    t. ! queue ! videocrop left=0   right=1920 ! videoconvert ! autovideosink \
    t. ! queue ! videocrop left=1920 right=0   ! videoconvert ! autovideosink
