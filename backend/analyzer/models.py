from django.db import models
from django.contrib.auth.models import User
from django.core.validators import MinValueValidator, MaxValueValidator
import json

class UserProfile(models.Model):
    GENDER_CHOICES = [
        ('M', 'Laki-laki'),
        ('F', 'Perempuan'),
    ]
    
    user = models.OneToOneField(User, on_delete=models.CASCADE)
    nama_lengkap = models.CharField(max_length=255)
    tanggal_lahir = models.DateField()
    tempat_lahir = models.CharField(max_length=255)
    gender = models.CharField(max_length=1, choices=GENDER_CHOICES)
    berat_badan = models.FloatField(null=True, blank=True, validators=[MinValueValidator(20), MaxValueValidator(300)])
    tinggi_badan = models.FloatField(null=True, blank=True, validators=[MinValueValidator(100), MaxValueValidator(250)])
    kadar_gula_terakhir = models.FloatField(null=True, blank=True, validators=[MinValueValidator(50), MaxValueValidator(500)])
    riwayat_penyakit = models.TextField(blank=True)
    tanggal_dibuat = models.DateTimeField(auto_now_add=True)
    tanggal_diupdate = models.DateTimeField(auto_now=True)
    
    def __str__(self):
        return f"{self.nama_lengkap} - {self.user.email}"
    
    @property
    def usia(self):
        from datetime import date
        today = date.today()
        return today.year - self.tanggal_lahir.year - ((today.month, today.day) < (self.tanggal_lahir.month, self.tanggal_lahir.day))
    
    @property
    def bmi(self):
        if self.berat_badan and self.tinggi_badan:
            tinggi_m = self.tinggi_badan / 100
            return round(self.berat_badan / (tinggi_m ** 2), 2)
        return None
    
    @property
    def status_gula_darah(self):
        if not self.kadar_gula_terakhir:
            return "Tidak ada data"
        
        if self.kadar_gula_terakhir < 70:
            return "Rendah (Hipoglikemia)"
        elif self.kadar_gula_terakhir <= 100:
            return "Normal"
        elif self.kadar_gula_terakhir <= 125:
            return "Prediabetes"
        else:
            return "Diabetes"

class NutritionAnalysis(models.Model):
    user = models.ForeignKey(User, on_delete=models.CASCADE, null=True, blank=True)
    image = models.ImageField(upload_to='nutrition_images/')
    extracted_text = models.TextField(blank=True)
    nutrition_analysis = models.JSONField(default=dict)
    insights = models.TextField(blank=True)
    diabetes_recommendation = models.TextField(blank=True)
    is_diabetes_friendly = models.BooleanField(default=False)
    created_at = models.DateTimeField(auto_now_add=True)

    class Meta:
        ordering = ['-created_at']

    def __str__(self):
        return f"Analisis {self.id} - {self.user.username} - {self.created_at.strftime('%Y-%m-%d %H:%M')}"

class Recipe(models.Model):
    DIFFICULTY_CHOICES = [
        ('mudah', 'Mudah'),
        ('sedang', 'Sedang'),
        ('sulit', 'Sulit'),
    ]
    
    user = models.ForeignKey(User, on_delete=models.CASCADE)
    nama_resep = models.CharField(max_length=255)
    deskripsi = models.TextField()
    bahan_bahan = models.JSONField(default=list)  # ["bahan1", "bahan2", ...]
    langkah_langkah = models.JSONField(default=list)  # ["step1", "step2", ...]
    budget_estimasi = models.IntegerField(null=True, blank=True)
    kalori_per_porsi = models.IntegerField(null=True, blank=True)
    karbohidrat = models.FloatField(null=True, blank=True)
    protein = models.FloatField(null=True, blank=True)
    lemak = models.FloatField(null=True, blank=True)
    serat = models.FloatField(null=True, blank=True)
    indeks_glikemik = models.CharField(max_length=50, blank=True)  # "Rendah", "Sedang", "Tinggi"
    tingkat_kesulitan = models.CharField(max_length=10, choices=DIFFICULTY_CHOICES, default='mudah')
    waktu_memasak = models.IntegerField(null=True, blank=True)  # dalam menit
    porsi = models.IntegerField(default=1)
    is_diabetes_friendly = models.BooleanField(default=True)
    created_at = models.DateTimeField(auto_now_add=True)
    updated_at = models.DateTimeField(auto_now=True)

    class Meta:
        ordering = ['-created_at']

    def __str__(self):
        return f"{self.nama_resep} - {self.user.username}"

class ChatMessage(models.Model):
    MESSAGE_TYPES = [
        ('user', 'User'),
        ('bot', 'Bot'),
        ('system', 'System'),
    ]
    
    user = models.ForeignKey(User, on_delete=models.CASCADE)
    message_type = models.CharField(max_length=10, choices=MESSAGE_TYPES)
    content = models.TextField()
    context = models.JSONField(default=dict, blank=True)  # Additional context like user health data
    created_at = models.DateTimeField(auto_now_add=True)

    class Meta:
        ordering = ['created_at']

    def __str__(self):
        return f"{self.message_type} - {self.user.username} - {self.created_at.strftime('%Y-%m-%d %H:%M')}"

class HealthLog(models.Model):
    LOG_TYPES = [
        ('gula_darah', 'Kadar Gula Darah'),
        ('berat_badan', 'Berat Badan'),
        ('tekanan_darah', 'Tekanan Darah'),
        ('aktivitas', 'Aktivitas Fisik'),
        ('makanan', 'Konsumsi Makanan'),
    ]
    
    user = models.ForeignKey(User, on_delete=models.CASCADE)
    log_type = models.CharField(max_length=20, choices=LOG_TYPES)
    nilai = models.FloatField()
    satuan = models.CharField(max_length=20)  # mg/dL, kg, mmHg, menit, kalori
    catatan = models.TextField(blank=True)
    tanggal_log = models.DateTimeField()
    created_at = models.DateTimeField(auto_now_add=True)

    class Meta:
        ordering = ['-tanggal_log']

    def __str__(self):
        return f"{self.user.username} - {self.log_type} - {self.nilai} {self.satuan}"