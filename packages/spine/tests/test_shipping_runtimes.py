"""Product CI runs on the runtimes named by the shipping images."""
from pathlib import Path
import re
import tomllib
import unittest


ROOT = Path(__file__).resolve().parents[3]
PRODUCT_JOBS = ("fast", "suite", "fixed")


class ShippingRuntimes(unittest.TestCase):
    def image_version(self, image):
        dockerfile = (ROOT / "Dockerfile").read_text(encoding="utf-8")
        tags = re.findall(rf"^FROM +(?:--\S+ +)*{image}:(\d+(?:\.\d+)*)(?=[-@\s]|$)",
                          dockerfile, re.M | re.I)
        self.assertEqual(len(tags), 1, f"Dockerfile must name one versioned {image} base image")
        return tags[0]

    def workflow_jobs(self, filename):
        workflow = (ROOT / ".github/workflows" / filename).read_text(encoding="utf-8")
        # Read the job blocks and setup steps by their workflow indentation.
        blocks = re.split(r"^  ([\w-]+): *$", workflow.split("\njobs:\n", 1)[1], flags=re.M)
        return dict(zip(blocks[1::2], blocks[2::2]))

    def assert_job_uses_runtime(self, job, job_block, image, version):
        versions = []
        for step in re.split(r"^      - ", job_block, flags=re.M)[1:]:
            if re.search(rf"^(?:        )?uses: actions/setup-{image}@", step, re.M):
                pin = re.search(rf"^          {image}-version: *(.*?) *(?:#.*)?$", step, re.M)
                self.assertIsNotNone(pin, f"{job} must set {image}-version")
                versions.append(pin[1].strip("'\x22"))
        self.assertEqual(versions, [version], f"{job} must use the image's {image}")

    def test_each_product_job_uses_the_images_python_and_node(self):
        jobs = self.workflow_jobs("checks.yml")
        for image in ("python", "node"):
            version = self.image_version(image)
            for job in PRODUCT_JOBS:
                with self.subTest(job=job, runtime=image):
                    self.assert_job_uses_runtime(job, jobs[job], image, version)

    def test_oracle_shards_use_the_images_python(self):
        jobs = self.workflow_jobs("ai-code-gates.yml")
        self.assert_job_uses_runtime("gates", jobs["gates"], "python", self.image_version("python"))

    def test_the_package_floor_matches_the_images_python_minor(self):
        image_minor = ".".join(self.image_version("python").split(".")[:2])
        with (ROOT / "packages/spine/pyproject.toml").open("rb") as metadata:
            project = tomllib.load(metadata)["project"]
        self.assertEqual(project["requires-python"], f">={image_minor}")


if __name__ == "__main__":
    unittest.main()
