# Practical 3: Partition Recovery

## Objective

Create a test partition, display it, delete it, recover it, and display it again using TestDisk.

> **Important:** These instructions use a disposable disk image file. Do not use `/dev/sda`, `/dev/nvme0n1`, or any real disk.

## 1. Install the Required Tools

Run this once:

```bash
sudo apt update
sudo apt install -y fdisk testdisk
```

## 2. Create a Safe Virtual Disk

Run these commands from the project folder:

```bash
cd /workspaces/Functional-2027
truncate -s 128M partition_lab.img
LOOP=$(sudo losetup --find --show --partscan partition_lab.img)
echo "$LOOP"
```

The output will look similar to:

```text
/dev/loop6
```

The value may be different on your system. Keep using the value stored in `$LOOP`.

## 3. Create a Partition

Open the virtual disk with `fdisk`:

```bash
sudo fdisk "$LOOP"
```

Enter these options inside `fdisk`:

```text
o
n
p
1
ENTER
+64M
w
```

Meaning:

- `o`: Create a DOS/MBR partition table
- `n`: Create a new partition
- `p`: Create a primary partition
- `1`: Use partition number 1
- `ENTER`: Accept the default first sector
- `+64M`: Set the partition size to 64 MB
- `w`: Save the changes

## 4. Format the Partition for Recovery Testing

This is preparation for TestDisk. It gives the partition a filesystem signature so TestDisk can find it after deletion.

```bash
sudo partprobe "$LOOP"

# In minimal containers, partprobe may register the partition without creating
# its /dev node because udevadm is unavailable.
PART="${LOOP}p1"
if [ ! -b "$PART" ]; then
	DEV=$(sudo cat "/sys/class/block/$(basename "$PART")/dev")
	sudo mknod "$PART" b "${DEV%:*}" "${DEV#*:}"
	sudo chmod 660 "$PART"
fi
sudo mkfs.ext4 -F "${LOOP}p1"
```

Do not mount the partition and do not store important data on it.

## 5. Display All Partitions

```bash
lsblk "$LOOP"
sudo fdisk -l "$LOOP"
```

You should see a partition similar to:

```text
loop6       128M disk
└─loop6p1    64M part
```

Take the first screenshot here.

## 6. Delete the Newly Created Partition

Open `fdisk` again:

```bash
sudo fdisk "$LOOP"
```

Enter:

```text
d
1
w
```

Meaning:

- `d`: Delete a partition
- `1`: Delete partition number 1
- `w`: Save the changes

Check that it is gone:

```bash
sudo partprobe "$LOOP"
lsblk "$LOOP"
sudo fdisk -l "$LOOP"
```

The partition should no longer be listed. Take the second screenshot here.

## 7. Recover the Deleted Partition

First detach the old loop device:

```bash
sudo losetup -d "$LOOP"
```

Start TestDisk using the image file:

```bash
sudo testdisk partition_lab.img
```

Use the following menu choices:

1. Select `partition_lab.img`.
2. Select `[Proceed]` and press **Enter**.
3. Select `Intel/PC partition` and press **Enter**.
4. Select `Analyse` and press **Enter**.
5. Select `Quick Search` and press **Enter**.
6. Wait for the search to finish.
7. Select the detected deleted partition.
8. Select `Write`.
9. Press `Y` to confirm.
10. Select `Quit`.

The image uses a DOS/MBR partition table, so choose `Intel/PC partition`, not `EFI GPT`.

## 8. Display All Recovered Partitions

Attach the recovered image again:

```bash
LOOP=$(sudo losetup --find --show --partscan partition_lab.img)
sudo partprobe "$LOOP"
```

Display the partitions:

```bash
lsblk "$LOOP"
sudo fdisk -l "$LOOP"
```

The recovered partition should appear again as `${LOOP}p1`.

Take the final screenshot here.

## Required Practical Steps

For the practical record, show these five steps:

1. Create a partition.
2. Display all partitions.
3. Delete the newly created partition.
4. Recover the partition using TestDisk.
5. Display all recovered partitions.

The `mkfs.ext4` command is only preparation so that TestDisk can identify the deleted partition.

## If TestDisk Shows No Partition

If Quick Search reports `No partition found`, check that:

- The partition was formatted with `mkfs.ext4 -F` before deletion.
- The loop device was detached before starting TestDisk.
- You selected `Intel/PC partition`.
- You ran TestDisk on `partition_lab.img`, not on a real disk.

## Clean Up After Screenshots

When the practical is complete:

```bash
sudo losetup -d "$LOOP"
rm partition_lab.img
```

This removes the disposable test image only.
