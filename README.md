# docker-chr-scripts
Maintenance scripts for official MikroTik CHR Docker container images

## getimage.py
Retrieves the CHR image based on its tag (version or channel) and generates a second image (with the "-full" suffix) with all optional packages installed.

Prerequisites:
* Python 3.x
* pexpect

Usage:

<span style="font-family:monospace">./getimage.py <em>tag</em></span>

Expected output:

```
$ ./getimage.py 7.24.7
Pulling mikrotik/chr:7.24.7...
Building mikrotik/chr:7.24.7-full using container chr-builder-1795960255622343616...
9ecab6093411c49c976d94273e6e62943937c212869a6677aba37a747b8e6a3e
Detected Address: 172.17.0.2/16, Gateway: 172.17.0.1
Waiting for package updates and clean shutdown...
Configuration finished and container stopped.
Committing container to mikrotik/chr:7.24.7-full...
sha256:54879f4884891071d8c047e54073aec41defc6e07c329bcd0b1443196ef67a1d
Successfully built mikrotik/chr:7.24.7-full.
Cleaning up container chr-builder-1795960255622343616...

$ docker image ls<br />
REPOSITORY                   TAG                IMAGE ID       CREATED          SIZE
mikrotik/chr                 7.24.7-full        e5a7d96b2879   14 minutes ago   364MB
mikrotik/chr                 7.24.7             7d2f78209918   10 days ago      229MB
```

## getlatest.py

Retrieves current versions for each release channel from MikroTik's upgrade site, checks these against the images currently installed in Docker, calls getimage.py for newer versions, and tags the new images with the appropriate channel names.

Prerequisites:
* Python 3.x
* pexpect

Usage:

<span style="font-family:monospace">./getlatest.py</span>

Expected output:

```
$ ./getlatest.py
• Checking long-term channel...
Current long-term release is 7.24.7.
Pulling mikrotik/chr:7.24.7...
Building mikrotik/chr:7.24.7-full using container chr-builder-1795960912620053050...
a9ea7f6db03feaf662ac911c75764535bc5af66a5beaee83ed948f2b83584d91
Detected Address: 172.17.0.2/16, Gateway: 172.17.0.1
Waiting for package updates and clean shutdown...
Configuration finished and container stopped.
Committing container to mikrotik/chr:7.24.7-full...
sha256:e5a7d96b2879ff2b9a1aa614d8dc4870b0cf4a0173453847a4a152457e8f9322
Successfully built mikrotik/chr:7.24.7-full.
Cleaning up container chr-builder-1795960912620053050...
• Checking stable channel...
Current stable release is 7.25.2.
Pulling mikrotik/chr:7.25.2...
Building mikrotik/chr:7.25.2-full using container chr-builder-1795960997765358619...
932429cbb796ba0736804010d91af6b8997e8a2a6a2d6c3b35bd18dc547a4247
Detected Address: 172.17.0.2/16, Gateway: 172.17.0.1
Waiting for package updates and clean shutdown...
Configuration finished and container stopped.
Committing container to mikrotik/chr:7.25.2-full...
sha256:1b28e72ae04d13bb73ede96badba2ddb1ed7569f9bfae84e3d18f03586a2031c
Successfully built mikrotik/chr:7.25.2-full.
Cleaning up container chr-builder-1795960997765358619...
• Checking testing channel...
Current testing release is 7.25.2.
Local base image (mikrotik/chr:7.25.2) already exists.
Local full image (mikrotik/chr:7.25.2-full) already exists.
• Checking development channel...
Current development release is 7.26beta8.
Pulling mikrotik/chr:7.26beta8...
Building mikrotik/chr:7.26beta8-full using container chr-builder-1795961081216017246...
df6d15c5fe69aad729e9dcac23c1940c5c0564124644ebdf56277510ae64f4a9
Detected Address: 172.17.0.2/16, Gateway: 172.17.0.1
Waiting for package updates and clean shutdown...
Configuration finished and container stopped.
Committing container to mikrotik/chr:7.26beta8-full...
sha256:546f4e3cb04c5420ccbd27cd0bf56dbb3bb9d923e0d08d3877b1bf3ca71e5848
Successfully built mikrotik/chr:7.26beta8-full.
Cleaning up container chr-builder-1795961081216017246...

$ docker image ls
REPOSITORY                   TAG                IMAGE ID       CREATED          SIZE
mikrotik/chr                 7.26beta8-full     546f4e3cb04c   11 minutes ago   364MB
mikrotik/chr                 development-full   546f4e3cb04c   11 minutes ago   364MB
mikrotik/chr                 7.25.2-full        1b28e72ae04d   12 minutes ago   364MB
mikrotik/chr                 stable-full        1b28e72ae04d   12 minutes ago   364MB
mikrotik/chr                 testing-full       1b28e72ae04d   12 minutes ago   364MB
mikrotik/chr                 7.24.7-full        e5a7d96b2879   14 minutes ago   364MB
mikrotik/chr                 long-term-full     e5a7d96b2879   14 minutes ago   364MB
mikrotik/chr                 7.26beta8          36afaf60bc0f   2 days ago       229MB
mikrotik/chr                 development        36afaf60bc0f   2 days ago       229MB
mikrotik/chr                 7.25.2             32153a4e72d0   9 days ago       229MB
mikrotik/chr                 stable             32153a4e72d0   9 days ago       229MB
mikrotik/chr                 testing            32153a4e72d0   9 days ago       229MB
mikrotik/chr                 7.24.7             7d2f78209918   10 days ago      229MB
mikrotik/chr                 long-term          7d2f78209918   10 days ago      229MB
```
