from django import forms  # <--- THIS WAS MISSING
from .models import SocialPost

class SocialPostForm(forms.ModelForm):
    class Meta:
        model = SocialPost
        fields = ['title', 'content', 'image', 'video']
        widgets = {
            'title': forms.TextInput(attrs={'class': 'form-input', 'placeholder': 'Enter a catchy title...', 'style': 'background:#252525; border:1px solid #333; color:white;'}),
            'content': forms.Textarea(attrs={'class': 'post-textarea', 'placeholder': "What's on your company's mind? Share news, updates, or media...", 'rows': 4}),
            'image': forms.FileInput(attrs={'style': 'display:none;', 'id': 'imageInput', 'accept': 'image/*'}),
            'video': forms.FileInput(attrs={'style': 'display:none;', 'id': 'videoInput', 'accept': 'video/*'}),
        }