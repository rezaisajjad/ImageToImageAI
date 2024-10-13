import boto3


class LiaraS3(object):
    def __init__(
        self,
        end_point: str,
        access_key: str,
        secret_key: str,
        bucket_name: str,
    ) -> None:
        self.LIARA_ENDPOINT = end_point
        self.LIARA_ACCESS_KEY = access_key
        self.LIARA_SECRET_KEY = secret_key
        self.LIARA_BUCKET_NAME = bucket_name
        self._init_client()

    def _init_client(self):
        self.client = boto3.client(
            "s3",
            aws_access_key_id=self.LIARA_ACCESS_KEY,
            aws_secret_access_key=self.LIARA_SECRET_KEY,
            endpoint_url=self.LIARA_ENDPOINT,
        )

    def upload_file_path(self, file_path: str, file_name: str):
        self.client.upload_file(file_path, self.LIARA_BUCKET_NAME, file_name)

    def upload_file_bytes(self, file_bytes: bytes, file_name: str):
        self.client.put_object(
            Bucket=self.LIARA_BUCKET_NAME, Key=file_name, Body=file_bytes
        )

    def create_folder(self, folder_name: str):
        if not folder_name.endswith("/"):
            folder_name += "/"
        self.client.put_object(Bucket=self.LIARA_BUCKET_NAME, Key=folder_name)

    def delete_file(self, file_name: str):
        self.client.delete_object(Bucket=self.LIARA_BUCKET_NAME, Key=file_name)

    def get_files(self, folder_name: str = ""):
        response = self.client.list_objects_v2(
            Bucket=self.LIARA_BUCKET_NAME, Prefix=folder_name
        )
        res = []
        if "Contents" in response:
            res.extend([item["Key"] for item in response["Contents"]])
        return res

    def get_url(self, file_name: str):
        return f"{self.LIARA_ENDPOINT}/{self.LIARA_BUCKET_NAME}/{file_name}"
