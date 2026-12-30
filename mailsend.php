<?php
if ($_SERVER["REQUEST_METHOD"] == "POST") {
    $to = "saccer.martic@gmail.com";
    $formType = $_POST['form_type'];
    $headers = "From: SACCER Web Portal <noreply@saccer-school.com>" . "\r\n" .
           "Reply-To: " . $_POST['email'] . "\r\n" .
           "Content-Type: text/html; charset=UTF-8\r\n";

    if ($formType == "admission") {
        // Data for Admission Form
        $subject = "New Admission Inquiry: " . $_POST['student_name'];
        $message = "
        <html>
        <head><title>Admission Inquiry</title></head>
        <body>
            <h2 style='color:#6EAC3A;'>Admission Application Details</h2>
            <p><strong>Student Name:</strong> {$_POST['student_name']}</p>
            <p><strong>Target Grade:</strong> {$_POST['target_grade']}</p>
            <p><strong>Date of Birth:</strong> {$_POST['dob']}</p>
            <p><strong>Phone:</strong> {$_POST['phone']}</p>
            <p><strong>Email:</strong> {$_POST['email']}</p>
            <p><strong>Message:</strong><br>{$_POST['message']}</p>
        </body>
        </html>";
    } else {
        // Data for Contact Form
        $subject = "New Contact Message from " . $_POST['name'];
        $message = "
        <html>
        <head><title>Contact Message</title></head>
        <body>
            <h2 style='color:#E80000;'>General Contact Message</h2>
            <p><strong>Name:</strong> {$_POST['name']}</p>
            <p><strong>Email:</strong> {$_POST['email']}</p>
            <p><strong>Message:</strong><br>{$_POST['message']}</p>
        </body>
        </html>";
    }

    // Send Mail
    if (mail($to, $subject, $message, $headers)) {
        echo "<script>alert('Message sent successfully!'); window.location.href='index.html';</script>";
    } else {
        echo "<script>alert('Failed to send message. Please try again.'); window.history.back();</script>";
    }
}
?>