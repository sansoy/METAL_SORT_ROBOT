package com.ur.urcap.examples.imagereceiver.impl;

import com.ur.urcap.api.contribution.InstallationNodeContribution;
import com.ur.urcap.api.domain.data.DataModel;
import com.ur.urcap.api.domain.script.ScriptWriter;
import com.ur.urcap.api.ui.annotation.Img;
import com.ur.urcap.api.ui.annotation.Label;
import com.ur.urcap.api.ui.component.ImgComponent;
import com.ur.urcap.api.ui.component.LabelComponent;

import javax.imageio.ImageIO;
import java.awt.image.BufferedImage;
import java.io.File;
import java.util.concurrent.Executors;
import java.util.concurrent.ScheduledExecutorService;
import java.util.concurrent.TimeUnit;

public class ImageReceiverInstallationNodeContribution
		implements InstallationNodeContribution, Runnable {

	static final String IMAGE_PATH = "/ursim/programs/realsense_capture.jpg";
	private static final int POLL_SECONDS = 2;

	@Img(id = "capture")
	private ImgComponent imgComponent;

	@Label(id = "status")
	private LabelComponent statusLabel;

	private ScheduledExecutorService poller;
	private long lastModified = -1;

	public ImageReceiverInstallationNodeContribution(DataModel model) {}

	/** Called by the scheduler every POLL_SECONDS — no anonymous class. */
	@Override
	public void run() {
		File f = new File(IMAGE_PATH);
		if (f.exists() && f.lastModified() != lastModified) {
			loadAndDisplay();
		}
	}

	@Override
	public void openView() {
		loadAndDisplay();
		poller = Executors.newSingleThreadScheduledExecutor();
		poller.scheduleAtFixedRate(this, POLL_SECONDS, POLL_SECONDS, TimeUnit.SECONDS);
	}

	@Override
	public void closeView() {
		if (poller != null) {
			poller.shutdownNow();
			poller = null;
		}
	}

	public boolean isDefined() {
		return true;
	}

	@Override
	public void generateScript(ScriptWriter writer) {
		writer.assign("image_receiver_path", "\"" + IMAGE_PATH + "\"");
	}

	private void loadAndDisplay() {
		File f = new File(IMAGE_PATH);
		if (!f.exists()) {
			if (statusLabel != null) statusLabel.setText("No image yet.");
			return;
		}
		try {
			BufferedImage img = ImageIO.read(f);
			if (img != null && imgComponent != null) {
				imgComponent.setImage(img);
				lastModified = f.lastModified();
				if (statusLabel != null) statusLabel.setText("Updated.");
			}
		} catch (Exception e) {
			if (statusLabel != null) statusLabel.setText("Error: " + e.getMessage());
		}
	}
}
