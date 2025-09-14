FROM numech/humble-l4t-base:latest

# 追加パッケージ
RUN apt-get update && apt-get install -y \
    ros-humble-cv-bridge \
    ros-humble-image-transport && \
    rm -rf /var/lib/apt/lists/*

# numpy を 1.x にダウングレード（cv_bridge互換）
RUN pip install "numpy<2"

# 作業ディレクトリ
WORKDIR /workspace

# src フォルダ作成（colcon の推奨構成）
RUN mkdir -p src

# 1. パッケージ雛形作成（src/ 配下に作る）
WORKDIR /workspace/src
RUN . /opt/ros/humble/setup.sh && ros2 pkg create --build-type ament_python my_stereo_pkg

# 2. Python ノードをコピー
COPY stereo_pub.py my_stereo_pkg/my_stereo_pkg/stereo_pub.py

# 3. setup.py を上書きコピー
COPY setup.py my_stereo_pkg/setup.py

# 4. colcon build（workspace に戻してビルド）
WORKDIR /workspace
RUN . /opt/ros/humble/setup.sh && colcon build --symlink-install --base-paths src && ls -R /workspace/src && sleep 30

# 実行時にROS2環境とワークスペースをsource
#ENTRYPOINT ["/bin/bash", "-c", "source /opt/ros/humble/setup.bash && source /workspace/install/setup.bash && exec \"$@\"", "--"]
CMD ["/bin/bash"]
