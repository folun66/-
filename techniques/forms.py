from django import forms

class TestForm(forms.Form):
    question_1 = forms.ChoiceField(choices=[('A','A'),('B','B'),('C','C'),('D','D')], widget=forms.RadioSelect)
    question_2 = forms.ChoiceField(choices=[('A','A'),('B','B'),('C','C'),('D','D')], widget=forms.RadioSelect)
    question_3 = forms.ChoiceField(choices=[('A','A'),('B','B'),('C','C'),('D','D')], widget=forms.RadioSelect)
    question_4 = forms.ChoiceField(choices=[('A','A'),('B','B'),('C','C'),('D','D')], widget=forms.RadioSelect)
    question_5 = forms.ChoiceField(choices=[('A','A'),('B','B'),('C','C'),('D','D')], widget=forms.RadioSelect)

class LabForm(forms.Form):
    answer = forms.CharField(max_length=500, widget=forms.TextInput(attrs={'class': 'form-control', 'placeholder': 'Введите ваш SQL payload...'}))
