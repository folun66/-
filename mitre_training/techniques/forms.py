from django import forms

class TestForm(forms.Form):
    q_choices = [('A','A'),('B','B'),('C','C'),('D','D')]
    question_1 = forms.ChoiceField(choices=q_choices, widget=forms.RadioSelect)
    question_2 = forms.ChoiceField(choices=q_choices, widget=forms.RadioSelect)
    question_3 = forms.ChoiceField(choices=q_choices, widget=forms.RadioSelect)
    question_4 = forms.ChoiceField(choices=q_choices, widget=forms.RadioSelect)
    question_5 = forms.ChoiceField(choices=q_choices, widget=forms.RadioSelect)

class LabForm(forms.Form):
    answer = forms.CharField(max_length=500, widget=forms.TextInput(attrs={
        'class': 'form-control bg-dark text-warning border-secondary font-monospace', 
        'placeholder': "Введите payload (например: admin' --)",
        'autocomplete': 'off'
    }))