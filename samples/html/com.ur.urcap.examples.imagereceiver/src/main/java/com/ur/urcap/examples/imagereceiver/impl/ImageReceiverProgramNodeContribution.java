package com.ur.urcap.examples.imagereceiver.impl;

import com.ur.urcap.api.contribution.ProgramNodeContribution;
import com.ur.urcap.api.domain.URCapAPI;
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

public class ImageReceiverProgramNodeContribution implements ProgramNodeContribution, Runnable {

	private final URCapAPI api;

	public ImageReceiverProgramNodeContribution(URCapAPI api, DataModel model) {
		this.api = api;
	}

	@Img(id = "capture")
	private ImgComponent imgComponent;

	@Label(id = "status")
	private LabelComponent statusLabel;

	private ScheduledExecutorService poller;
	private long lastModified = -1;

	@Override
	public void run() {
		File f = new File(ImageReceiverInstallationNodeContribution.IMAGE_PATH);
		if (f.exists() && f.lastModified() != lastModified) {
			loadAndDisplay();
		}
	}

	@Override
	public void openView() {
		loadAndDisplay();
		poller = Executors.newSingleThreadScheduledExecutor();
		poller.scheduleAtFixedRate(this, 2, 2, TimeUnit.SECONDS);
	}

	@Override
	public void closeView() {
		if (poller != null) { poller.shutdownNow(); poller = null; }
	}

	private void loadAndDisplay() {
		File f = new File(ImageReceiverInstallationNodeContribution.IMAGE_PATH);
		if (!f.exists()) {
			if (statusLabel != null) statusLabel.setText("No image yet.");
			return;
		}
		try {
			BufferedImage img = ImageIO.read(f);
			if (img != null && imgComponent != null) imgComponent.setImage(img);
			if (statusLabel != null) statusLabel.setText("Updated.");
			lastModified = f.lastModified();
		} catch (Exception e) {
			if (statusLabel != null) statusLabel.setText("Error: " + e.getMessage());
		}
	}

	@Override
	public String getTitle() {
		return "Image Receiver";
	}

	@Override
	public boolean isDefined() {
		ImageReceiverInstallationNodeContribution installation = getInstallation();
		return installation != null && installation.isDefined();
	}

	@Override
	public void generateScript(ScriptWriter writer) {
		ImageReceiverInstallationNodeContribution installation = getInstallation();
		writer.appendLine("textmsg(\"Image Receiver: image ready at " + ImageReceiverInstallationNodeContribution.IMAGE_PATH + "\")");
	}

	private ImageReceiverInstallationNodeContribution getInstallation() {
		return api.getInstallationNode(ImageReceiverInstallationNodeContribution.class);
	}
}
