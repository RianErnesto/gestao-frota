from django.core.exceptions import ValidationError
from django.core.files.uploadedfile import SimpleUploadedFile
from django.test import TestCase, override_settings


class ValidateCpfTest(TestCase):
    def test_valid_cpf_with_punctuation(self):
        from app.utils.validators import validate_cpf
        validate_cpf("529.982.247-25")

    def test_valid_cpf_digits_only(self):
        from app.utils.validators import validate_cpf
        validate_cpf("52998224725")

    def test_invalid_cpf_wrong_check_digits(self):
        from app.utils.validators import validate_cpf
        with self.assertRaises(ValidationError):
            validate_cpf("529.982.247-99")

    def test_invalid_cpf_all_same_digits(self):
        from app.utils.validators import validate_cpf
        with self.assertRaises(ValidationError):
            validate_cpf("111.111.111-11")

    def test_invalid_cpf_wrong_length(self):
        from app.utils.validators import validate_cpf
        with self.assertRaises(ValidationError):
            validate_cpf("123")


class ValidateBrazilianPlateTest(TestCase):
    def test_valid_old_format(self):
        from app.utils.validators import validate_brazilian_plate
        validate_brazilian_plate("ABC-1234")

    def test_valid_mercosul_format(self):
        from app.utils.validators import validate_brazilian_plate
        validate_brazilian_plate("ABC1D23")

    def test_invalid_plate(self):
        from app.utils.validators import validate_brazilian_plate
        with self.assertRaises(ValidationError):
            validate_brazilian_plate("INVALID")

    def test_invalid_plate_lowercase(self):
        from app.utils.validators import validate_brazilian_plate
        with self.assertRaises(ValidationError):
            validate_brazilian_plate("abc-1234")


class ValidatePhotoSizeTest(TestCase):
    @override_settings(MAX_PHOTO_SIZE_MB=1)
    def test_photo_exceeds_max_size(self):
        from app.utils.validators import validate_photo_size
        from app.utils.validators import BYTES_PER_MB
        large_file = SimpleUploadedFile("photo.jpg", b"x" * (2 * BYTES_PER_MB))
        with self.assertRaises(ValidationError):
            validate_photo_size(large_file)

    @override_settings(MAX_PHOTO_SIZE_MB=5)
    def test_photo_within_size_limit(self):
        from app.utils.validators import validate_photo_size
        small_file = SimpleUploadedFile("photo.jpg", b"x" * 1024)
        validate_photo_size(small_file)


class ValidatePhotoFormatTest(TestCase):
    def test_valid_jpeg(self):
        from app.utils.validators import validate_photo_format
        file = SimpleUploadedFile("photo.jpg", b"fake", content_type="image/jpeg")
        validate_photo_format(file)

    def test_valid_png(self):
        from app.utils.validators import validate_photo_format
        file = SimpleUploadedFile("photo.png", b"fake", content_type="image/png")
        validate_photo_format(file)

    def test_invalid_format_gif(self):
        from app.utils.validators import validate_photo_format
        file = SimpleUploadedFile("photo.gif", b"fake", content_type="image/gif")
        with self.assertRaises(ValidationError):
            validate_photo_format(file)
