import boto3
from botocore.exceptions import ClientError

ec2 = boto3.client('ec2')

def lambda_handler(event, context):

    print("========== AWS Cloud Cost Optimization ==========")

    deleted_snapshots = 0
    unattached_volumes = 0

    # Delete Stale EBS Snapshots
    snapshots = ec2.describe_snapshots(OwnerIds=['self'])['Snapshots']

    print(f"Total Snapshots Found : {len(snapshots)}")

    for snapshot in snapshots:

        snapshot_id = snapshot['SnapshotId']
        volume_id = snapshot.get('VolumeId')

        if not volume_id:
            try:
                ec2.delete_snapshot(SnapshotId=snapshot_id)
                deleted_snapshots += 1
                print(f"Deleted Snapshot : {snapshot_id} (No Volume)")
            except ClientError as e:
                print(f"Error deleting {snapshot_id}: {e}")

            continue

        try:
            volume = ec2.describe_volumes(
                VolumeIds=[volume_id]
            )['Volumes'][0]

            if len(volume['Attachments']) == 0:
                ec2.delete_snapshot(SnapshotId=snapshot_id)
                deleted_snapshots += 1
                print(f"Deleted Snapshot : {snapshot_id} (Volume not attached)")

        except ClientError as e:

            if e.response['Error']['Code'] == 'InvalidVolume.NotFound':
                try:
                    ec2.delete_snapshot(SnapshotId=snapshot_id)
                    deleted_snapshots += 1
                    print(f"Deleted Snapshot : {snapshot_id} (Volume deleted)")
                except ClientError as delete_error:
                    print(delete_error)

    # Find Unattached EBS Volumes
    print("\n========== Unattached EBS Volumes ==========")

    volumes = ec2.describe_volumes()['Volumes']

    for volume in volumes:

        if len(volume['Attachments']) == 0:

            unattached_volumes += 1

            print("-----------------------------------")
            print(f"Volume ID : {volume['VolumeId']}")
            print(f"Size      : {volume['Size']} GB")
            print(f"State     : {volume['State']}")
            print(f"AZ        : {volume['AvailabilityZone']}")

            # Uncomment only if you want automatic deletion
            #
            # ec2.delete_volume(
            #     VolumeId=volume['VolumeId']
            # )
            #
            # print("Volume Deleted")

    # Summary
    print("\n========== Summary ==========")
    print(f"Snapshots Deleted : {deleted_snapshots}")
    print(f"Unused Volumes    : {unattached_volumes}")
    print("Execution Completed")

    return {
        "statusCode": 200,
        "body": {
            "DeletedSnapshots": deleted_snapshots,
            "UnusedVolumes": unattached_volumes
        }
    }
